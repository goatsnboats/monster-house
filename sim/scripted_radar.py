"""Scripted radar: pretend kids walk up on their own, over and over, with no window.
It sends exactly what the fake radar (and the real radar) sends (ICD-002, SIM-002).

    .venv/bin/python -m sim.scripted_radar            # loops until Ctrl-C
    .venv/bin/python -m sim.scripted_radar --once     # one round, then quits

One round (about 2 minutes): one kid walks up, goes to the door and leaves (the Step 4
story); a quiet spell; two kids walk up together and stand a while; then nobody until the
monster has gone back to sleep. For trying the brain and the phone page over SSH, where
the fake radar's window can't open.
"""

from __future__ import annotations

import argparse
import logging
import time

from shared.mqtt_client import DEFAULT_HOST, DEFAULT_PORT
from shared.radar_frame import load_radar_site
from sim.fake_radar import RadarLink
from sim.pretend_visit import ONE_KID, ONE_KID_S, path
from sim.radar_model import RadarModel

log = logging.getLogger("scripted_radar")

FRAME_S = 0.1
TWO_KIDS_AT = ONE_KID_S + 10                    # after the first story and a quiet spell
TWO_KIDS = [path((TWO_KIDS_AT, -1.0, 5.5), (TWO_KIDS_AT + 3.5, -1.0, 2.0), (TWO_KIDS_AT + 30, -1.0, 2.0),
                 (TWO_KIDS_AT + 35, -1.0, 6.5)),
            path((TWO_KIDS_AT + 0.4, 1.5, 5.5), (TWO_KIDS_AT + 3.9, 1.5, 2.0), (TWO_KIDS_AT + 30, 1.5, 2.0),
                 (TWO_KIDS_AT + 35, 1.5, 6.5))]
ROUND_S = TWO_KIDS_AT + 35 + 35                 # then quiet: goodbye (5 s) and sleep (20 s)


def kids_at(t: float):
    """Who is out there `t` seconds into a round."""
    return ONE_KID(t) + [k for walk in TWO_KIDS for k in walk(t)]


PARTS = {3.0: "one kid walks up the path", TWO_KIDS_AT: "two kids walk up together",
         TWO_KIDS_AT + 30: "the two kids leave"}     # seconds into a round -> a line for the log


def main(argv=None) -> int:
    logging.basicConfig(level=logging.INFO, format="%(asctime)s %(name)s %(levelname)s %(message)s")
    p = argparse.ArgumentParser(prog="python -m sim.scripted_radar", description=__doc__.split("\n\n")[0])
    p.add_argument("--host", default=DEFAULT_HOST)
    p.add_argument("--port", type=int, default=DEFAULT_PORT)
    p.add_argument("--once", action="store_true", help="one round, then quit")
    args = p.parse_args(argv)

    site = load_radar_site()
    link = RadarLink(args.host, args.port)
    link.start()
    model = RadarModel(site)
    start = time.monotonic()
    rounds = 0
    told: set[float] = set()
    try:
        while True:
            t = time.monotonic() - start
            if t >= ROUND_S:
                rounds += 1
                if args.once:
                    break
                start += ROUND_S
                t -= ROUND_S
                told.clear()
                log.info("round %d done; starting again", rounds)
            if link.reconnected:                     # a fresh model sends every slot again
                link.reconnected = False
                model = RadarModel(site)
            for at, line in PARTS.items():
                if t >= at and at not in told:
                    told.add(at)
                    log.info("%s", line)
            link.publish(model.frame(t, kids_at(t)))
            time.sleep(FRAME_S)
    except KeyboardInterrupt:
        pass
    finally:
        link.stop()                                  # says "offline", like the real radar's last-will
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
