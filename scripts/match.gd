extends Node3D

const Fighter = preload("res://scripts/fighter.gd")
var player: Fighter
var opponent: Fighter
var camera: Camera3D
var bars: Array[ProgressBar] = []
var status: Label
var ai_timer := 0.0
var ended := false
var previous_jab := false
var previous_cross := false

func box(at: Vector3, size: Vector3, color: Color) -> MeshInstance3D:
	var m := MeshInstance3D.new()
	var mesh := BoxMesh.new()
	mesh.size = size
	m.mesh = mesh
	var mat := StandardMaterial3D.new()
	mat.albedo_color = color
	m.material_override = mat
	add_child(m)
	m.position = at
	return m

func _ready() -> void:
	var env := WorldEnvironment.new()
	env.environment = Environment.new()
	env.environment.background_mode = Environment.BG_COLOR
	env.environment.background_color = Color(0.035,0.045,0.065)
	env.environment.ambient_light_source = Environment.AMBIENT_SOURCE_COLOR
	env.environment.ambient_light_color = Color.WHITE
	env.environment.ambient_light_energy = 0.65
	add_child(env)
	box(Vector3(0,-0.3,0),Vector3(8.6,0.6,8.6),Color(0.16,0.29,0.42))
	box(Vector3(0,-0.65,0),Vector3(24,0.1,24),Color(0.06,0.07,0.09))
	for x in [-4.0,4.0]:
		for z in [-4.0,4.0]:
			box(Vector3(x,0.9,z),Vector3(0.22,1.8,0.22),Color.RED if x*z > 0 else Color.ROYAL_BLUE)
		for y in [0.5,0.9,1.3,1.7]:
			box(Vector3(x,y,0),Vector3(0.055,0.055,8),Color.WHITE)
			box(Vector3(0,y,x),Vector3(8,0.055,0.055),Color.WHITE)
	for x in [-3.0,3.0]:
		var light := OmniLight3D.new()
		add_child(light)
		light.position = Vector3(x,5,2)
		light.omni_range = 14
		light.light_energy = 2.2
		light.shadow_enabled = true
	player = Fighter.new()
	player.tint = Color.ROYAL_BLUE
	add_child(player)
	player.position = Vector3(0,0,1.4)
	opponent = Fighter.new()
	opponent.tint = Color.CRIMSON
	add_child(opponent)
	opponent.position = Vector3(0,0,-1.4)
	camera = Camera3D.new()
	add_child(camera)
	camera.current = true
	camera.position = Vector3(0,3.4,5.5)
	camera.look_at(Vector3(0,1.2,0))
	var layer := CanvasLayer.new()
	add_child(layer)
	var panel := VBoxContainer.new()
	layer.add_child(panel)
	panel.position = Vector2(24,20)
	for title in ["PLAYER HEALTH","PLAYER STAMINA","OPPONENT HEALTH","OPPONENT STAMINA"]:
		var label := Label.new()
		label.text = title
		panel.add_child(label)
		var bar := ProgressBar.new()
		bar.custom_minimum_size = Vector2(270,18)
		bar.value = 100
		panel.add_child(bar)
		bars.append(bar)
	status = Label.new()
	status.text = "WASD: Move | J: Jab | K: Cross | Space: Block | R: Restart"
	panel.add_child(status)

func _physics_process(delta: float) -> void:
	if Input.is_physical_key_pressed(KEY_R):
		get_tree().reload_current_scene()
		return
	if ended:
		return
	var movement := Vector3.ZERO
	if Input.is_physical_key_pressed(KEY_W): movement.z -= 1
	if Input.is_physical_key_pressed(KEY_S): movement.z += 1
	if Input.is_physical_key_pressed(KEY_A): movement.x -= 1
	if Input.is_physical_key_pressed(KEY_D): movement.x += 1
	player.blocking = Input.is_physical_key_pressed(KEY_SPACE) and player.attack_time <= 0
	var jab := Input.is_physical_key_pressed(KEY_J)
	var cross := Input.is_physical_key_pressed(KEY_K)
	if jab and not previous_jab: player.punch(false)
	if cross and not previous_cross: player.punch(true)
	previous_jab = jab
	previous_cross = cross
	player.tick(delta,movement,opponent)
	var offset := player.position-opponent.position
	ai_timer -= delta
	if ai_timer <= 0:
		ai_timer = randf_range(0.45,0.95)
		opponent.blocking = randf() < 0.22 and opponent.attack_time <= 0
		if offset.length() < 1.65:
			opponent.punch(randf() < 0.35)
	var move := offset.normalized() if offset.length() > 1.15 else Vector3.ZERO
	opponent.tick(delta,move,player)
	bars[0].value = player.health
	bars[1].value = player.stamina
	bars[2].value = opponent.health
	bars[3].value = opponent.stamina
	var desired := player.position + Vector3(0,3.4,4.1)
	camera.position = camera.position.lerp(desired,minf(1,delta*5))
	camera.look_at((player.position+opponent.position)*0.5+Vector3.UP*1.2)
	if player.health <= 0 or opponent.health <= 0:
		ended = true
		status.text = ("YOU WIN — KO!" if opponent.health <= 0 else "OPPONENT WINS — KO!") + " Press R to restart."
