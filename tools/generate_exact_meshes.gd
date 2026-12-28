extends SceneTree
## Emit explicit ArrayMesh resources for draw-command experiments.
## Unlike the GLB gallery assets, these arrays are not passed through an importer.

const DEST := "res://assets/meshes/exact/"

func _initialize() -> void:
	var triangle := PackedVector3Array([Vector3(-0.5, -0.5, 0), Vector3(0, 0.5, 0), Vector3(0.5, -0.5, 0)])
	var quad := PackedVector3Array([Vector3(-0.5, -0.5, 0), Vector3(0.5, -0.5, 0), Vector3(0.5, 0.5, 0), Vector3(-0.5, 0.5, 0)])
	var quad_uv := PackedVector2Array([Vector2(0, 1), Vector2(1, 1), Vector2(1, 0), Vector2(0, 0)])
	# Godot front-facing triangle winding is clockwise.
	var indices := PackedInt32Array([0, 2, 1, 0, 3, 2])
	var expanded := PackedVector3Array()
	var expanded_uv := PackedVector2Array()
	for i in indices:
		expanded.append(quad[i])
		expanded_uv.append(quad_uv[i])
	var ok := true
	ok = save_fixture("triangle", Mesh.PRIMITIVE_TRIANGLES, triangle, PackedVector2Array([Vector2(0, 1), Vector2(0.5, 0), Vector2(1, 1)])) and ok
	ok = save_fixture("quad_indexed", Mesh.PRIMITIVE_TRIANGLES, quad, quad_uv, indices) and ok
	ok = save_fixture("quad_non_indexed", Mesh.PRIMITIVE_TRIANGLES, expanded, expanded_uv) and ok
	ok = save_fixture("lines", Mesh.PRIMITIVE_LINES, PackedVector3Array([quad[0], quad[2], quad[1], quad[3]])) and ok
	ok = save_fixture("points", Mesh.PRIMITIVE_POINTS, triangle) and ok
	quit(0 if ok else 1)

func save_fixture(id: String, primitive: Mesh.PrimitiveType, vertices: PackedVector3Array, uvs := PackedVector2Array(), indices := PackedInt32Array()) -> bool:
	var arrays: Array = []
	arrays.resize(Mesh.ARRAY_MAX)
	arrays[Mesh.ARRAY_VERTEX] = vertices
	if not uvs.is_empty():
		var normals := PackedVector3Array()
		var tangents := PackedFloat32Array()
		for _i in vertices.size():
			normals.append(Vector3.BACK)
			tangents.append_array(PackedFloat32Array([1, 0, 0, -1]))
		arrays[Mesh.ARRAY_NORMAL] = normals
		arrays[Mesh.ARRAY_TEX_UV] = uvs
		arrays[Mesh.ARRAY_TANGENT] = tangents
	if not indices.is_empty():
		arrays[Mesh.ARRAY_INDEX] = indices
	var mesh := ArrayMesh.new()
	mesh.resource_name = id
	mesh.add_surface_from_arrays(primitive, arrays)
	var error := ResourceSaver.save(mesh, DEST + id + ".tres")
	if error != OK:
		push_error("Failed saving %s: %s" % [id, error])
		return false
	print("%s vertices=%d indices=%d primitive=%d" % [id, mesh.surface_get_array_len(0), mesh.surface_get_array_index_len(0), primitive])
	return true
