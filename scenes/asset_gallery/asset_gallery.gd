extends Node3D
## Visual inspection only. This is not a benchmark or an R1 frame-order experiment.

const MANIFEST_PATH := "res://assets/manifest.json"

func _ready() -> void:
	var environment := Environment.new()
	environment.background_mode = Environment.BG_COLOR
	environment.background_color = Color(0.095, 0.12, 0.16)
	environment.ambient_light_source = Environment.AMBIENT_SOURCE_COLOR
	environment.ambient_light_color = Color(0.9, 0.93, 1.0)
	environment.ambient_light_energy = 0.65
	var world_environment := WorldEnvironment.new()
	world_environment.environment = environment
	add_child(world_environment)
	var key_light := DirectionalLight3D.new()
	key_light.rotation_degrees = Vector3(-48, -32, 0)
	key_light.light_energy = 1.1
	key_light.shadow_enabled = true
	add_child(key_light)
	var camera := Camera3D.new()
	camera.projection = Camera3D.PROJECTION_ORTHOGONAL
	camera.size = 10.5
	add_child(camera)
	camera.position = Vector3(0, 7.2, 13)
	camera.look_at(Vector3(0, 0.4, 0))
	camera.current = true

	var floor_mesh := PlaneMesh.new()
	floor_mesh.size = Vector2(17, 10)
	var ground := MeshInstance3D.new()
	ground.mesh = floor_mesh
	var ground_mat := StandardMaterial3D.new()
	ground_mat.albedo_color = Color(0.22, 0.25, 0.29)
	ground_mat.roughness = 1.0
	ground.material_override = ground_mat
	add_child(ground)

	var manifest: Dictionary = JSON.parse_string(FileAccess.get_file_as_string(MANIFEST_PATH))
	var positions := [
		Vector3(-5.2, 0.7, -2.2), Vector3(-2.6, 0.7, -2.2), Vector3(0, 0.7, -2.2), Vector3(2.6, 0.52, -2.2), Vector3(5.2, 0.52, -2.2),
		Vector3(-5.2, 0, 1.7), Vector3(-2.6, 0, 1.7), Vector3(0, 0, 1.7)
	]
	for i in manifest["meshes"].size():
		var entry: Dictionary = manifest["meshes"][i]
		show_model(entry, positions[i], i)
	var glass := MeshInstance3D.new()
	var sphere := SphereMesh.new()
	sphere.radius = 0.62
	sphere.height = 1.24
	glass.mesh = sphere
	glass.material_override = load("res://assets/materials/glass.tres")
	add_child(glass)
	glass.position = Vector3(2.6, 0.65, 1.7)
	add_label("glass / alpha blend", Vector3(2.6, 0.12, 2.9))
	var gradient := MeshInstance3D.new()
	var quad := QuadMesh.new()
	quad.size = Vector2(1.4, 1.4)
	gradient.mesh = quad
	gradient.material_override = load("res://assets/materials/alpha_gradient.tres")
	add_child(gradient)
	gradient.position = Vector3(5.2, 0.8, 1.7)
	add_label("alpha gradient", Vector3(5.2, 0.12, 2.9))

func show_model(entry: Dictionary, pos: Vector3, index: int) -> void:
	var packed: PackedScene = load("res://" + entry["path"])
	if packed == null:
		push_error("Missing asset: " + entry["path"])
		return
	var instance := packed.instantiate() as Node3D
	if instance == null:
		push_error("Not a Node3D asset")
		return
	add_child(instance)
	instance.position = pos
	if index >= 3 and index != 4:
		instance.rotation_degrees.y = -20
	var mesh_node := find_mesh(instance)
	if mesh_node != null:
		for surface_index in entry["surfaces"].size():
			mesh_node.set_surface_override_material(surface_index, load("res://assets/materials/%s.tres" % entry["surfaces"][surface_index]["material"]))
	add_label(str(entry["id"]), Vector3(pos.x, 0.12, pos.z + 1.2))

func find_mesh(node: Node) -> MeshInstance3D:
	if node is MeshInstance3D:
		return node as MeshInstance3D
	for child in node.get_children():
		var found := find_mesh(child)
		if found != null:
			return found
	return null

func add_label(content: String, pos: Vector3) -> void:
	var label := Label3D.new()
	label.text = content
	label.font_size = 32
	label.pixel_size = 0.0065
	label.modulate = Color(0.83, 0.89, 0.98)
	label.billboard = BaseMaterial3D.BILLBOARD_ENABLED
	add_child(label)
	label.position = pos
