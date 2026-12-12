from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch
from bot import precompute_state as state


class QueueWriteTests(unittest.TestCase):
    def test_preserve_lease_heartbeat_and_reason_changes(self):
        with tempfile.TemporaryDirectory() as tmp, patch.object(state, 'STATE_DIR', Path(tmp)), \
                patch.object(state.time, 'time') as now:
            now.return_value = 100
            state.enqueue('task', 'P1', lease=300)
            def block(reason='batch_lock_busy', **extra):
                return state.write('task', 'blocked', priority='P1', reason=reason, **extra)
            first = block()
            now.return_value = 101
            self.assertEqual(first, block())
            self.assertEqual(block(remaining=1)['updated_at'], 101)
            now.return_value = 102
            self.assertEqual(block('higher_priority_waiting')['updated_at'], 102)
            now.return_value = 117
            heartbeat = block('higher_priority_waiting')
            self.assertEqual((heartbeat['updated_at'], heartbeat['ready_until'],
                              heartbeat['waiting_since']), (117, 400, 100))
            self.assertEqual(block('foreground_busy')['ready_until'], 0)
