#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Telescope park watcher (runs all the time as the roof-mount service).

Every few seconds: ask INDI whether the mount is parked and tell the ESP.
The ESP then refuses CLOSE from its web page and from the 433 remote while
the telescope is not parked. If nothing arrives for 30 s (this service
stopped, StellarMate off, Ekos not running), the ESP shows "unknown" and
allows closing with a warning.
"""
import time

import roof_config as C
from roof_common import log, mount_parked, esp_report_mount


def main():
    last, last_sent, esp_ok = "start", 0.0, True
    log.info("mount watcher started (%s)", C.MOUNT_DEVICE)
    while True:
        parked = mount_parked()
        if parked != last:
            log.info("mount watcher: telescope %s",
                     {True: "PARKED", False: "NOT parked", None: "state unknown"}[parked])
            last = parked
            last_sent = 0.0                      # report a change at once
        now = time.time()
        if parked is not None and now - last_sent >= C.MOUNT_REPORT_SECONDS:
            try:
                esp_report_mount(parked)
                last_sent = now
                if not esp_ok:
                    log.info("mount watcher: ESP reachable again")
                esp_ok = True
            except Exception as e:
                if esp_ok:
                    log.warning("mount watcher: ESP not reachable: %s", e)
                esp_ok = False
        time.sleep(2)


if __name__ == "__main__":
    main()
