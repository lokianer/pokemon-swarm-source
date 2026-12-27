# Android second screen

The two `.aar` files are the prebuilt Android part of [godot-dual-screen](https://github.com/P1tayaa/godot-dual-screen)
0.2.0 (commit da8c32d, MIT licence, see `LICENSE`). Its scene system is not used here, only the singleton
`DualScreenAndroid`: it shows one Godot texture on the second display of a device such as the AYN Thor and sends the
fingers back. `src/screens/android_screen.gd` is the only place in the game that talks to it.
