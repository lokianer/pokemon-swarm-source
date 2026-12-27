class_name SecondScreen
extends Node
## A second display for the control panel. This base has none. On a PC it is a window (WindowScreen), on Android the
## lower screen of a handheld (AndroidScreen).

## The user has closed it, or the display is gone.
signal closed
## There is a display that was not there before.
@warning_ignore("unused_signal") # only children find that out
signal appeared


func is_available() -> bool:
	return false


## Shows the panel there. `at` is where it would be on a PC.
func open(_panel: PixelScreen, _at: ScreenPlan.Place) -> void:
	push_error("There is no second screen")


## Gives the panel back: afterwards it has no parent.
func close() -> void:
	closed.emit()
