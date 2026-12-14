extends CharacterBody3D

var health: float = 100.0
var stamina: float = 100.0
var blocking := false
var attack_time := 0.0
var attack_length := 0.0
var attack_damage := 0.0
var hit_done := false
var striking: MeshInstance3D
var left: MeshInstance3D
var right: MeshInstance3D
var tint := Color.RED

func part(mesh: Mesh, at: Vector3, color: Color) -> MeshInstance3D:
	var m := MeshInstance3D.new()
	m.mesh = mesh
	var mat := StandardMaterial3D.new()
	mat.albedo_color = color
	m.material_override = mat
	add_child(m)
	m.position = at
	return m

func sphere(at: Vector3, size: Vector3, color: Color) -> MeshInstance3D:
	var mesh := SphereMesh.new()
	var m := part(mesh, at, color)
	m.scale = size
	return m

func _ready() -> void:
	collision_layer = 1
	collision_mask = 1
	var shape := CollisionShape3D.new()
	var capsule := CapsuleShape3D.new()
	capsule.radius = 0.34
	capsule.height = 1.8
	shape.shape = capsule
	add_child(shape)
	shape.position.y = 0.9
	var skin := Color(0.72, 0.46, 0.31)
	sphere(Vector3(0,1.35,0),Vector3(0.75,0.85,0.48),skin)
	sphere(Vector3(0,1.93,0),Vector3(0.43,0.48,0.43),skin)
	sphere(Vector3(0,0.91,0),Vector3(0.69,0.48,0.49),tint)
	for side in [-1,1]:
		sphere(Vector3(side*0.18,0.48,0),Vector3(0.27,0.83,0.29),skin)
		sphere(Vector3(side*0.18,0.12,-0.08),Vector3(0.31,0.23,0.48),Color(0.08,0.08,0.09))
		sphere(Vector3(side*0.38,1.43,-0.08),Vector3(0.25,0.55,0.26),skin)
	left = sphere(Vector3(-0.32,1.65,-0.38),Vector3(0.34,0.34,0.38),tint)
	right = sphere(Vector3(0.32,1.65,-0.38),Vector3(0.34,0.34,0.38),tint)

func punch(cross: bool) -> void:
	var cost := 18.0 if cross else 9.0
	if attack_time > 0 or blocking or stamina < cost or health <= 0:
		return
	stamina -= cost
	attack_length = 0.62 if cross else 0.38
	attack_time = attack_length
	attack_damage = 22.0 if cross else 12.0
	striking = right if cross else left
	hit_done = false

func tick(delta: float, direction: Vector3, target: CharacterBody3D) -> void:
	if health <= 0:
		return
	var aim := target.global_position - global_position
	aim.y = 0
	if aim.length() > 0.01:
		look_at(global_position + aim, Vector3.UP)
	velocity = direction.limit_length() * (1.25 if blocking else 2.8)
	if attack_time > 0:
		velocity *= 0.4
	move_and_slide()
	position.x = clampf(position.x,-3.65,3.65)
	position.z = clampf(position.z,-3.65,3.65)
	left.position = Vector3(-0.32,1.82 if blocking else 1.65,-0.38)
	right.position = Vector3(0.32,1.82 if blocking else 1.65,-0.38)
	if attack_time > 0:
		attack_time = maxf(0,attack_time-delta)
		var progress := 1.0-attack_time/attack_length
		striking.position.z -= sin(progress*PI)*0.85
		if not hit_done and progress >= 0.25 and progress <= 0.8:
			var query := PhysicsShapeQueryParameters3D.new()
			var ball := SphereShape3D.new()
			ball.radius = 0.24
			query.shape = ball
			query.transform = Transform3D(Basis.IDENTITY,striking.global_position)
			query.exclude = [get_rid()]
			for result in get_world_3d().direct_space_state.intersect_shape(query):
				if result.collider == target:
					target.receive_hit(attack_damage)
					hit_done = true
					break
	else:
		stamina = minf(100,stamina+delta*(5.0 if blocking else 17.0))

func receive_hit(damage: float) -> void:
	if blocking and stamina >= 8:
		stamina -= 8
		damage *= 0.2
	health = maxf(0,health-damage)
	if health <= 0:
		rotation.z = PI/2
