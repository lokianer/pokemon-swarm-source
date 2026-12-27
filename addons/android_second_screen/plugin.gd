@tool
extends EditorPlugin
## Hands the ready-made extension to every Android build.

var _export: EditorExportPlugin = preload("export_plugin.gd").new()


func _enter_tree() -> void:
	add_export_plugin(_export)


func _exit_tree() -> void:
	remove_export_plugin(_export)
