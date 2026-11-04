import os
from compiler.interpreter.environment import KidlangRuntimeError
def run_game_window(width, height, title, background, sprite_configs,collision_rules=None, run_body=None, label_configs=None,text_for=None, on_ready=None):
    collision_rules = collision_rules or []
    label_configs = label_configs or []
    try:
        import arcade
    except Exception:
        raise KidlangRuntimeError(
            "To make a game window you need the 'arcade' library "
            "(install it with:  pip install arcade)."
        )
    warned = set()
    def warn_once(message):
        if message not in warned:
            warned.add(message)
            print(f"Heads up: {message}")

    def lookup_color(name, default):
        if not isinstance(name, str):
            return default
        key = name.strip().upper().replace(" ", "_")
        color = getattr(arcade.color, key, None)
        if color is None:
            warn_once(
                f"I don't know the color '{name}', so I'll use a default one. "
                "Try colors like \"white\", \"red\", \"yellow\", or \"sky blue\"."
            )
            return default
        return color
    def check_font(name):
        if not isinstance(name, str) or not name.strip():
            return
        try:
            import pyglet
            if not pyglet.font.have_font(name):
                warn_once(
                    f"I couldn't find the font '{name}', so I'll use the "
                    "default one instead."
                )
        except Exception:
            # if we can't check fonts, just let arcade fall back quietly
            pass
    class KidGame(arcade.Window):
        def __init__(self):
            super().__init__(int(width), int(height), str(title))
            self.background_color = lookup_color(background, arcade.color.BLACK)
            self.sprites = arcade.SpriteList()
            self.meta = []
            self.held_keys = set()
            self.by_name = {}
            self.lookup_color = lookup_color

            # On-screen text labels.  Each label keeps its raw color/font from
            # the program; the actual color object is resolved when drawing.
            self.labels = []
            for cfg in label_configs:
                self._add_label(cfg)
            for cfg in sprite_configs:
                sprite = self._build_sprite(cfg)
                sprite.center_x = float(cfg.get("x", 0))  #
                sprite.center_y = float(cfg.get("y", 0))
                speed = float(cfg.get("speed") or 0)
                bounce = bool(cfg.get("bounce"))
                if bounce:
                    sprite.change_x = speed
                    sprite.change_y = speed
                self.sprites.append(sprite)
                if cfg.get("name"):
                    self.by_name[cfg["name"]] = sprite
                self.meta.append(
                    {
                        "sprite": sprite,
                        "speed": speed,
                        "bounce": bounce,
                        "controls": cfg.get("controls"),
                    }
                )
            # resolve collision rules to actual sprites (edge-triggered)
            self.collisions = []
            for rule in collision_rules:
                sprite_a = self.by_name.get(rule["a"])
                sprite_b = self.by_name.get(rule["b"])
                if sprite_a is None or sprite_b is None:
                    missing = rule["a"] if sprite_a is None else rule["b"]
                    raise KidlangRuntimeError(
                        f"There's no sprite called '{missing}' to check for hits."
                    )
                self.collisions.append(
                    {"a": sprite_a, "b": sprite_b, "body": rule["body"], "touching": False}
                )

        def _add_label(self, cfg):
            check_font(cfg.get("font"))
            self.labels.append(
                {
                    # If "text_expr" is set, it's re-evaluated every frame so
                    # values like the score stay up to date.  Otherwise "text"
                    # is a fixed snapshot string.
                    "text_expr": cfg.get("text_expr"),
                    "text": cfg.get("text", ""),
                    "x": float(cfg.get("x", 0)),
                    "y": float(cfg.get("y", 0)),
                    "color": lookup_color(cfg.get("color"), arcade.color.WHITE),
                    "size": float(cfg.get("size") or 20),
                    "font": cfg.get("font") or None,
                }
            )

        def add_text(self, text, x, y, color=None, size=None, font=None):
            """Add a fixed text label while the game is running."""
            self._add_label(
                {"text": text, "x": x, "y": y, "color": color, "size": size, "font": font}
            )

        def _build_sprite(self, cfg):
            image = cfg.get("image")
            if isinstance(image, str) and os.path.isfile(image):
                try:
                    return arcade.Sprite(image)
                except Exception:
                    pass
            # no image file: draw a friendly colored shape instead
            name = image.lower() if isinstance(image, str) else ""
            if "ball" in name or "circle" in name:
                return arcade.SpriteCircle(25, arcade.color.RED)
            return arcade.SpriteSolidColor(50, 50, color=arcade.color.SKY_BLUE)
        def on_draw(self):
            self.clear()
            self.sprites.draw()
            for lab in self.labels:
                text = lab["text"]
                if lab["text_expr"] is not None and text_for is not None:
                    # re-evaluate each frame so values like the score update
                    try:
                        text = text_for(lab["text_expr"])
                    except Exception:
                        text = ""
                arcade.draw_text(
                    str(text), lab["x"], lab["y"],
                    lab["color"], lab["size"], font_name=lab["font"] or ("Arial",),
                )
        def on_update(self, delta_time):
            for m in self.meta:
                sprite = m["sprite"]
                if m["controls"] == "arrows":
                    step = m["speed"] or 5
                    sprite.change_x = 0
                    sprite.change_y = 0
                    if arcade.key.LEFT in self.held_keys:
                        sprite.change_x = -step
                    if arcade.key.RIGHT in self.held_keys:
                        sprite.change_x = step
                    if arcade.key.DOWN in self.held_keys:
                        sprite.change_y = -step
                    if arcade.key.UP in self.held_keys:
                        sprite.change_y = step

                sprite.center_x += sprite.change_x
                sprite.center_y += sprite.change_y

                if m["bounce"]:
                    if sprite.left < 0 or sprite.right > self.width:
                        sprite.change_x = -sprite.change_x
                        sprite.center_x += sprite.change_x
                    if sprite.bottom < 0 or sprite.top > self.height:
                        sprite.change_y = -sprite.change_y
                        sprite.center_y += sprite.change_y
                else:
                    # keep keyboard-controlled sprites inside the window
                    if sprite.left < 0:
                        sprite.left = 0
                    if sprite.right > self.width:
                        sprite.right = self.width
                    if sprite.bottom < 0:
                        sprite.bottom = 0
                    if sprite.top > self.height:
                        sprite.top = self.height

            # collisions: run each rule's body once when the two sprites
            # *start* touching (so it fires once per hit, not every frame)
            for rule in self.collisions:
                touching = arcade.check_for_collision(rule["a"], rule["b"])
                if touching and not rule["touching"] and run_body is not None:
                    run_body(rule["body"])
                rule["touching"] = touching

        def on_key_press(self, key, modifiers):
            if key == arcade.key.ESCAPE:
                self.close()
                return
            self.held_keys.add(key)

        def on_key_release(self, key, modifiers):
            self.held_keys.discard(key)

    game = KidGame()
    if on_ready is not None:
        on_ready(game)
    arcade.run()
    if on_ready is not None:
        on_ready(None)
