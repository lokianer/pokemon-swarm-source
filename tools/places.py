"""Where things outside of the project are. tools/places.json can name other places, the file belongs to one computer only:

    {"source": "D:/pokefirered-expansion", "builds": "D:/builds", "android": "D:/android",
     "signing": "C:/Users/me/.pokemon-swarm-signing", "engine": "D:/engine"}

source    the sources the pictures and sounds are taken from, only read
builds    where finished programs go, a folder for each version
android   a folder with jdk-17, android-sdk and gradle. Without it JAVA_HOME and the usual folders of the system count
signing   a folder with the own key for Android, see sign_android.py. Without it the debug key of Godot counts
engine    where tools/engine/build.py builds the slim engine, see slim_engine.py
"""
import json, os

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__))).replace("\\", "/")
_FILE = ROOT + "/tools/places.json"
_KNOWN = json.load(open(_FILE, encoding="utf-8")) if os.path.exists(_FILE) else {}
SOURCE = _KNOWN.get("source", os.path.dirname(ROOT) + "/pokefirered-expansion")
BUILDS = _KNOWN.get("builds", os.path.dirname(ROOT) + "/pokemon-swarm-builds")
ANDROID = _KNOWN.get("android", "")
SIGNING = _KNOWN.get("signing", os.path.expanduser("~").replace("\\", "/") + "/.pokemon-swarm-signing")
ENGINE = _KNOWN.get("engine", os.path.dirname(ROOT) + "/pokemon-swarm-engine")
