# QNX scheduling reliability

The updated native runtime raises recovery agent priority by one via `pthread_setschedparam` (conservative ceiling 63), checks the configured priority and records the mode. Stress workers retain inherited priority. `MOIRAI_EQUAL_PRIORITY=1` selects inherited scheduling. No deadlines, tick size or stress workload were relaxed. Failed prerequisites record agent, operation, job and observed/limit times. On the POSIX host scheduling is inherited.

Run `py -3 tools\compare_scheduling.py --repeats 10` after `scripts\build-deploy.cmd`, with no simultaneous dashboard experiments. Results are saved in timestamped `evidence/qnx-scheduling/` folders. Both modes achieved 7/10 successful attempts in the retained native comparison; one isolated attempt had a heartbeat startup timeout before a summary. No improvement was established. See [full results](RESULTS.md) and [raw report](../evidence/qnx-scheduling/20261213T192737432184Z/report.json).

QNX API references: https://www.qnx.com/developers/docs/8.0/com.qnx.doc.neutrino.lib_ref/topic/p/pthread_setschedparam.html . This is an empirical experiment, not a worst-case guarantee.
