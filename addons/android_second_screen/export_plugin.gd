@tool
extends EditorExportPlugin
## Adds the library of the extension, see README.md.


func _get_name() -> String:
	return "AndroidSecondScreen"


func _supports_platform(platform: EditorExportPlatform) -> bool:
	return platform is EditorExportPlatformAndroid


## Paths start below res://addons/.
func _get_android_libraries(_platform: EditorExportPlatform, debug: bool) -> PackedStringArray:
	return PackedStringArray(["android_second_screen/dual-screen-android-%s.aar" % ("debug" if debug else "release")])
