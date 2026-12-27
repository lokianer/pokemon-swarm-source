class_name RoundPage
extends MenuPage
## A round is played: nothing of the menus is to be seen. Going back and START open the start menu.


func rows() -> Array[Array]:
	return []


func upper_key(_entry: StringName) -> String:
	return "round"


func upper(_entry: StringName) -> PageView:
	return _nothing()


func lower(_entry: StringName) -> PageView:
	return _nothing()


func back() -> bool:
	flow.start()
	return true


func _nothing() -> PageView:
	var view: PageView = PageView.new()
	view.is_empty = true
	view.shows_field = true
	return view
