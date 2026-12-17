import importlib.util
import json
import os
from pathlib import Path
import subprocess
import sys
import tempfile
from types import SimpleNamespace as NS
import unittest
from unittest.mock import Mock, patch

ROOT = Path(__file__).resolve().parents[1]
spec = importlib.util.spec_from_file_location('yard_agents', ROOT / 'agents/yard_agents.py')
agents = importlib.util.module_from_spec(spec)
spec.loader.exec_module(agents)


def response(*blocks, reason='tool_use'):
    return NS(content=list(blocks), stop_reason=reason)


def call(name='search_luez', arguments=None, id='call-1'):
    return NS(type='tool_use', name=name, input=arguments or {'query': 'safety'}, id=id)


class AgentTests(unittest.TestCase):
    def test_schemas_match_python_required_parameters(self):
        specs = {s['name']: s['input_schema'] for s in agents.tool_specs()}
        self.assertEqual(specs['detect']['required'], ['day', 'mode'])
        self.assertEqual(specs['search_luez']['required'], ['query'])
        for s in specs.values():
            self.assertFalse(s['additionalProperties'])

    def test_invalid_input_and_rule_overrides_are_rejected_before_execution(self):
        for name, inputs in [('detect', {'day': 4}), ('check_luez', {'day': 5}),
            ('run_twin', {'day': 4, 'yard_staff': 0}), ('run_twin', {'day': 4, 'yard_staff': True}),
            ('run_twin', {'day': 4, 'disable_luez': True}), ('check_luez', {'day': 4, 'mode': 'C'}),
            ('search_luez', {'query': 'safety', 'k': -1}), ('search_luez', {'query': ' '}),
            ('execute', {'code': 'anything'})]:
            with self.subTest(name=name, inputs=inputs), self.assertRaises(ValueError):
                agents.call_tool(name, inputs)

    def test_missing_or_placeholder_key_does_not_run_offline_or_call_api(self):
        for value in ['', '   ', 'your-key-here']:
            client = NS(messages=NS(create=Mock()))
            with patch.dict(os.environ, {'ANTHROPIC_API_KEY': value}), self.assertRaisesRegex(ValueError, 'ANTHROPIC_API_KEY'):
                agents.run_live('planner', 'task', client=client)
            client.messages.create.assert_not_called()

    @patch.dict(os.environ, {'ANTHROPIC_API_KEY': 'test-only'})
    def test_multiple_tool_calls_keep_order_ids_error_results_and_complete_json(self):
        create = Mock(side_effect=[response(call('unknown', id='bad'), call(id='good')),
            response(NS(type='text', text='Complete'), reason='end_turn')])
        with patch.object(agents, 'search_luez', wraps=agents.search_luez):
            # Replace only execution so a large JSON result can exercise transport intact.
            original = agents.call_tool
            def execute(name, arguments):
                return {'text': 'x' * 25000} if name == 'search_luez' else original(name, arguments)
            with patch.object(agents, 'call_tool', side_effect=execute):
                text, trace = agents.run_live('planner', 'task', client=NS(messages=NS(create=create)))
        self.assertEqual(text, 'Complete')
        self.assertEqual(len(trace), 2)
        results = create.call_args_list[1].kwargs['messages'][2]['content']
        self.assertEqual([r['tool_use_id'] for r in results], ['bad', 'good'])
        self.assertTrue(results[0]['is_error'])
        self.assertFalse(results[1]['is_error'])
        self.assertEqual(len(json.loads(results[1]['content'])['text']), 25000)

    @patch.dict(os.environ, {'ANTHROPIC_API_KEY': 'test-only'})
    def test_subprocess_errors_are_tool_results_and_allow_model_recovery(self):
        create = Mock(side_effect=[response(call()), response(NS(type='text', text='Could not read the model.'), reason='end_turn')])
        with patch.object(agents, 'call_tool', side_effect=subprocess.TimeoutExpired('node', 30)):
            _, trace = agents.run_live('watch', 'task', client=NS(messages=NS(create=create)))
        self.assertIn('TimeoutExpired', trace[0]['output']['error'])
        self.assertTrue(create.call_args_list[1].kwargs['messages'][2]['content'][0]['is_error'])

    @patch.dict(os.environ, {'ANTHROPIC_API_KEY': 'test-only'})
    def test_partial_empty_api_failure_and_turn_limit_are_not_successes(self):
        for responses in [[response(call(), reason='max_tokens')],
                          [response(reason='end_turn')], [RuntimeError('secret-value')],
                          [response(reason='pause_turn')] * 12]:
            create = Mock(side_effect=responses)
            with self.subTest(responses=responses), self.assertRaises(RuntimeError) as ctx:
                agents.run_live('watch', 'task', client=NS(messages=NS(create=create)))
            self.assertNotIn('secret-value', str(ctx.exception))

    def test_committed_offline_traces_reproduce(self):
        for agent in ['planner', 'watch', 'review']:
            with self.subTest(agent=agent):
                expected = json.loads((agents.OUT / f'{agent}_tools.json').read_text(encoding='utf-8'))
                self.assertEqual(agents.run_offline(agent, 4), expected)

    def test_cli_missing_key_fails_without_touching_recordings(self):
        before = {p.name: p.read_bytes() for p in agents.OUT.glob('*.json')}
        env = dict(os.environ)
        env.pop('ANTHROPIC_API_KEY', None)
        result = subprocess.run([sys.executable, str(ROOT / 'agents/yard_agents.py'), 'planner'],
                                capture_output=True, text=True, env=env, timeout=10)
        self.assertEqual(result.returncode, 1)
        self.assertIn('ANTHROPIC_API_KEY', result.stderr)
        self.assertEqual(before, {p.name: p.read_bytes() for p in agents.OUT.glob('*.json')})

    def test_build_works_outside_project_and_is_repeatable(self):
        before = (ROOT / 'index.html').read_bytes()
        subprocess.run([sys.executable, str(ROOT / 'build.py')], cwd=tempfile.gettempdir(),
                       capture_output=True, check=True, timeout=10)
        self.assertEqual(before, (ROOT / 'index.html').read_bytes())

    def test_builder_escapes_script_terminators_in_embedded_json(self):
        build_spec = importlib.util.spec_from_file_location('yard_build', ROOT / 'build.py')
        builder = importlib.util.module_from_spec(build_spec)
        build_spec.loader.exec_module(builder)
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            (root / 'agents/recorded').mkdir(parents=True)
            (root / 'template.html').write_text('/*SIM*/\n/*AGENTS*/\n/*CLAUSES*/', encoding='utf-8')
            (root / 'sim.js').write_text('// simulator', encoding='utf-8')
            for name in ['agents/recorded/narratives.json', 'agents/luez_clauses.json']:
                (root / name).write_text(json.dumps({'text': '</script><script>unexpected</script>'}), encoding='utf-8')
            with patch.object(builder, 'ROOT', root):
                builder.build()
            self.assertNotIn('</script>', (root / 'index.html').read_text(encoding='utf-8'))


if __name__ == '__main__':
    unittest.main()
