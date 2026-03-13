import logging

# I want to see logs in the terminal AND save them to a file at the same time
# so I need two handlers - one for each destination

def setup_logger():
    my_logger = logging.getLogger("trading_bot")
    my_logger.setLevel(logging.DEBUG)  # DEBUG = show literally everything, even the boring stuff

    # this makes logs look like: [2024-01-01 12:00:00] INFO - whatever happened
    log_format = logging.Formatter(
        "[%(asctime)s] %(levelname)s - %(message)s",
        datefmt="%Y-%m-%d %H:%M:%S"
    )

    # handler 1 - prints to terminal so I can watch things happen in real time
    terminal_handler = logging.StreamHandler()
    terminal_handler.setLevel(logging.INFO)  # only show INFO and above here, not every tiny debug line
    terminal_handler.setFormatter(log_format)

    # handler 2 - writes everything to bot.log
    # really helpful when something breaks at 2am and I need to scroll back and see what went wrong
    file_handler = logging.FileHandler("bot.log")
    file_handler.setLevel(logging.DEBUG)  # log EVERYTHING to the file just in case
    file_handler.setFormatter(log_format)

    my_logger.addHandler(terminal_handler)
    my_logger.addHandler(file_handler)

    return my_logger


# I create the logger once here and import it everywhere else
# instead of calling setup_logger() in every single file
logger = setup_logger()
