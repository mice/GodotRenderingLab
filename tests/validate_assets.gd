extends SceneTree
## Validate actual imported resources in Godot, and exact Mesh array contracts.
## This checks asset readiness, not actual GPU draws or renderer features.

var failures := 0
var checked := 0

func _initialize() -> void:
	var data = JSON.parse_string(FileAccess.get_file_as_string("res://assets/manifest.json"))
	if not data is Dictionary:
		push_error("Cannot read manifest")
		quit(1)
		return
	for entry in data["meshes"]:
		validate_model(entry)
	for entry in data["textures"]:
		validate_texture(entry)
	for entry in data["materials"]:
		validate_material(entry)
	for entry in data["exact_meshes"]:
		validate_exact_mesh(entry)
	print("ASSET_VALIDATION %s checked=%d failures=%d Godot=%s" % ["PASS" if failures == 0 else "FAIL", checked, failures, Engine.get_version_info()["string"]])
	quit(0 if failures == 0 else 1)

func check(ok: bool, message: String) -> void:
	if not ok:
		failures += 1
		push_error(message)

func find_mesh(node: Node) -> MeshInstance3D:
	if node is MeshInstance3D:
		return node as MeshInstance3D
	for child in node.get_children():
		var found := find_mesh(child)
		if found != null:
			return found
	return null

func validate_model(entry: Dictionary) -> void:
	checked += 1
	var packed := load("res://" + entry["path"]) as PackedScene
	check(packed != null, "Cannot load GLB " + entry["id"])
	if packed == null:
		return
	var scene := packed.instantiate()
	var mi := find_mesh(scene)
	check(mi != null and mi.mesh != null, "GLB has no MeshInstance3D " + entry["id"])
	if mi != null and mi.mesh != null:
		var mesh := mi.mesh
		var expected: Array = entry["surfaces"]
		check(mesh.get_surface_count() == expected.size(), "GLB surface count mismatch " + entry["id"])
		for i in min(mesh.get_surface_count(), expected.size()):
			var arrays := mesh.surface_get_arrays(i)
			var v = arrays[Mesh.ARRAY_VERTEX]
			var idx = arrays[Mesh.ARRAY_INDEX]
			var index_count: int = idx.size() if idx != null else 0
			check(v != null and v.size() > 0, "Empty vertex array " + entry["id"])
			# Imported counts deliberately observed, not assumed equal to source counts.
			print("GLB %s surface=%d source=%d/%d imported=%d/%d" % [entry["id"],i,expected[i]["vertices"],expected[i]["indices"],v.size(),index_count])
			var material := load("res://assets/materials/%s.tres" % expected[i]["material"]) as Material
			check(material != null, "Missing surface material for " + entry["id"])
	scene.free()

func validate_texture(entry: Dictionary) -> void:
	checked += 1
	var texture := load("res://" + entry["path"]) as Texture2D
	check(texture != null, "Cannot load texture " + entry["id"])
	if texture != null:
		check(texture.get_width() == int(entry["width"]) and texture.get_height() == int(entry["height"]), "Texture size mismatch " + entry["id"])

func validate_material(entry: Dictionary) -> void:
	checked += 1
	var material := load("res://" + entry["path"]) as StandardMaterial3D
	check(material != null, "Cannot load material " + entry["id"])
	if material == null:
		return
	var mode: String = entry["alpha_mode"]
	var expected: int = BaseMaterial3D.TRANSPARENCY_DISABLED
	if mode == "cutout":
		expected = BaseMaterial3D.TRANSPARENCY_ALPHA_SCISSOR
	elif mode == "blend":
		expected = BaseMaterial3D.TRANSPARENCY_ALPHA
	check(material.transparency == expected, "Transparency mismatch " + entry["id"])
	if entry["albedo_texture"] != null:
		check(material.albedo_texture != null and material.albedo_texture.resource_path == "res://assets/textures/%s.png" % entry["albedo_texture"], "Albedo texture binding mismatch " + entry["id"])
	if entry["normal_texture"] != null:
		check(material.normal_enabled and material.normal_texture != null and material.normal_texture.resource_path == "res://assets/textures/%s.png" % entry["normal_texture"], "Normal texture binding mismatch " + entry["id"])

func validate_exact_mesh(entry: Dictionary) -> void:
	checked += 1
	var mesh := load("res://" + entry["path"]) as ArrayMesh
	check(mesh != null, "Cannot load exact mesh " + entry["id"])
	if mesh == null:
		return
	check(mesh.get_surface_count() == 1, "Exact mesh surface count mismatch " + entry["id"])
	if mesh.get_surface_count() != 1:
		return
	var expected: int = {"triangles": Mesh.PRIMITIVE_TRIANGLES, "lines": Mesh.PRIMITIVE_LINES, "points": Mesh.PRIMITIVE_POINTS}[entry["primitive"]]
	var vc := mesh.surface_get_array_len(0)
	# Godot may expose -1 for a missing index array; normalize absence to zero.
	var ic := maxi(0,mesh.surface_get_array_index_len(0))
	check(mesh.surface_get_primitive_type(0) == expected, "Exact primitive mismatch " + entry["id"])
	check(vc == int(entry["vertices"]) and ic == int(entry["indices"]), "Exact count mismatch " + entry["id"])
	print("EXACT %s %d/%d primitive=%d" % [entry["id"],vc,ic,expected])
