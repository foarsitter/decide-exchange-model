import logging
import sys

from decide.model.observers.observer import Observable
from decide.model.observers.observer import Observer

logger = logging.getLogger(__name__)

LEVEL_DEFAULT = 1
LEVEL_VERBOSE = 2


class Logger(Observer):
    LOG_LEVEL = 2

    def update(self, observable, notification_type, **kwargs) -> None:  # noqa: ARG002
        if notification_type == Observable.LOG and Logger.LOG_LEVEL > LEVEL_DEFAULT:
            logger.info("LOG:", kwargs["message"])  # noqa: PLE1205
        elif notification_type == Observable.EXECUTED and Logger.LOG_LEVEL > LEVEL_VERBOSE:
            logger.info("LOG: Executed exchange")
        elif notification_type == Observable.REMOVED and Logger.LOG_LEVEL > LEVEL_VERBOSE:
            logger.info("LOG: Removed %s exchange(s)", len(kwargs["removed"]))
        elif notification_type == Observable.FINISHED_ROUND and Logger.LOG_LEVEL > LEVEL_DEFAULT:
            sys.stdout.write(
                "\rLOG: Finished round {} with {} exchanges".format(
                    kwargs["iteration"],
                    len(kwargs["realized"]),
                ),
            )
        elif notification_type == Observable.CLOSE and Logger.LOG_LEVEL > LEVEL_DEFAULT:
            sys.stdout.write("\n")
