import traceback

def error_info(e):
	return "".join(traceback.format_exception(type(e), e, e.__traceback__))