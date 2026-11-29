
import unittest
import math

from core.pcb import PCB, ProcessState


class TestPCB(unittest.TestCase):

    def setUp(self):
        self.process = PCB(
            pid=1001,
            ppid=0,
            name="Chrome"
        )

    def test_valid_pcb_creation(self):
        self.assertEqual(self.process.pid, 1001)
        self.assertEqual(self.process.name, "Chrome")
        self.assertEqual(self.process.state, ProcessState.NEW)

    def test_invalid_pid(self):
        for pid in [0, -1, 1.5, True]:
            with self.subTest(pid=pid):
                with self.assertRaises(ValueError):
                    PCB(pid, 0, "Chrome")

    def test_invalid_ppid(self):
        for ppid in [-1, 1.5, True]:
            with self.subTest(ppid=ppid):
                with self.assertRaises(ValueError):
                    PCB(1001, ppid, "Chrome")

    def test_empty_name(self):
        with self.assertRaises(ValueError):
            PCB(1001, 0, "   ")

    def test_non_string_name(self):
        with self.assertRaises(ValueError):
            PCB(1001, 0, 123)

    def test_name_is_trimmed(self):
        process = PCB(1001, 0, " Chrome ")
        self.assertEqual(process.name, "Chrome")

    def test_name_too_long(self):
        with self.assertRaises(ValueError):
            PCB(1001, 0, "A" * 151)

    def test_invalid_state(self):
        with self.assertRaises(ValueError):
            PCB(1001, 0, "Chrome", state="READY")

    def test_invalid_priority(self):
        for priority in [0, -1, 1.5, True]:
            with self.subTest(priority=priority):
                with self.assertRaises(ValueError):
                    PCB(1001, 0, "Chrome", priority=priority)

    def test_invalid_memory(self):
        for memory in [0, -10, "large", True, math.inf, math.nan]:
            with self.subTest(memory=memory):
                with self.assertRaises(ValueError):
                    PCB(1001, 0, "Chrome", memory_size=memory)

    def test_invalid_cpu_time(self):
        for cpu_time in [-1, "fast", True, math.inf, math.nan]:
            with self.subTest(cpu_time=cpu_time):
                with self.assertRaises(ValueError):
                    PCB(1001, 0, "Chrome", cpu_time=cpu_time)

    def test_invalid_creation_time(self):
        with self.assertRaises(ValueError):
            PCB(1001, 0, "Chrome", creation_time="today")

    def test_add_thread(self):
        self.process.add_thread(2001)
        self.assertIn(2001, self.process.threads)

    def test_duplicate_thread_not_added(self):
        self.process.add_thread(2001)
        self.process.add_thread(2001)

        self.assertEqual(self.process.threads, [2001])

    def test_invalid_thread_id(self):
        for tid in [0, -1, 1.5, "2001", True]:
            with self.subTest(tid=tid):
                with self.assertRaises(ValueError):
                    self.process.add_thread(tid)

    def test_remove_thread(self):
        self.process.add_thread(2001)
        self.process.remove_thread(2001)

        self.assertNotIn(2001, self.process.threads)

    def test_remove_missing_thread(self):
        self.process.remove_thread(2001)
        self.assertEqual(self.process.threads, [])

    def test_set_valid_state(self):
        self.process.set_state(ProcessState.READY)
        self.assertEqual(self.process.state, ProcessState.READY)

    def test_set_invalid_state(self):
        with self.assertRaises(ValueError):
            self.process.set_state("RUNNING")

    def test_add_cpu_time(self):
        self.process.add_cpu_time(2.5)
        self.assertEqual(self.process.cpu_time, 2.5)

    def test_invalid_cpu_time_increment(self):
        for value in [-1, "fast", True, math.inf, math.nan]:
            with self.subTest(value=value):
                with self.assertRaises(ValueError):
                    self.process.add_cpu_time(value)

    def test_get_info(self):
        info = self.process.get_info()

        self.assertEqual(info["pid"], 1001)
        self.assertEqual(info["name"], "Chrome")
        self.assertEqual(info["state"], "New")

    def test_get_info_returns_thread_copy(self):
        self.process.add_thread(2001)

        info = self.process.get_info()
        info["threads"].clear()

        self.assertEqual(self.process.threads, [2001])


if __name__ == "__main__":
    unittest.main(verbosity=2)
