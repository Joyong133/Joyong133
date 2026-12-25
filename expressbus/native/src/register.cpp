#include "kworld.h"
#include <gdextension_interface.h>
#include <godot_cpp/godot.hpp>
using namespace godot;
static void init(ModuleInitializationLevel l) { if (l == MODULE_INITIALIZATION_LEVEL_SCENE) ClassDB::register_class<kb::KWorld>(); }
static void fini(ModuleInitializationLevel) {}
extern "C" GDExtensionBool GDE_EXPORT kworld_init(GDExtensionInterfaceGetProcAddress g, GDExtensionClassLibraryPtr lib, GDExtensionInitialization *r) { godot::GDExtensionBinding::InitObject o(g, lib, r); o.register_initializer(init); o.register_terminator(fini); o.set_minimum_library_initialization_level(MODULE_INITIALIZATION_LEVEL_SCENE); return o.init(); }
