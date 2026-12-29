class_name WebPage
## Opens a page in the browser of the player. The tests press every button there is: without a window nothing opens.

## The last page that was asked for.
static var last: String = ""


static func open(address: String) -> void:
	last = address
	if DisplayServer.get_name() != "headless":
		OS.shell_open(address)
