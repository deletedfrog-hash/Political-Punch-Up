# Stage 1

Import project.godot in Godot 4 and press F5. WASD moves, J jabs, K crosses, Space blocks, R restarts. Approach the opponent to land punches. No external assets required.

Fighter logic lives in scripts/fighter.gd; arena, AI, HUD and camera in scripts/match.gd. Future work: rigged models, facial damage, career data, touch controls and Android export.

Manual tests: movement at ring edges, misses at distance, hits at close range, blocking, stamina recovery, knockout and restart. Runtime testing pending.
