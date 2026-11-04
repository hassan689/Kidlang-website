import os
import math
import json
import random
import sys
import urllib.request
import urllib.error
from compiler.token import TokenType
from compiler.abstract_syntax_tree import (
    Program,
    Block,
    Literal,
    Variable,
    Grouping,
    Unary,
    Power,
    Factor,
    Term,
    Comparison,
    Equality,
    LogicAnd,
    LogicOr,
    Assignment,
    Call,
    Get,
    Index,
    ListLiteral,
    DictLiteral,
    VarDeclaration,
    ExpressionStatement,
    IfStatement,
    WhileStatement,
    RepeatStatement,
    SayStatement,
    ReturnStatement,
    FunctionDeclaration,
    WindowDeclaration,
    SpriteDeclaration,
    CollisionRule,
    BackgroundStatement,
    MoveStatement,
    SpeedStatement,
    BounceStatement,
    PlayStatement,
    StopSoundStatement,
    RecordStatement,
    BeepStatement,
    PlayNoteStatement,
)
from compiler.interpreter.environment import Environment, KidlangRuntimeError
class ReturnSignal(Exception):

    def __init__(self, value):
        self.value = value
class KidFunction:

    def __init__(self, declaration, closure):
        self.declaration = declaration
        self.closure = closure  # scope where the function was defined

    @property
    def name(self):
        return self.declaration.name

    @property
    def arity(self):
        return len(self.declaration.params)

    def call(self, interpreter, arguments):
        env = Environment(self.closure)
        for name, value in zip(self.declaration.params, arguments):
            env.define(name, value)
        try:
            interpreter.execute_block(self.declaration.body.statements, env)
        except ReturnSignal as ret:
            return ret.value
        return None

    def __str__(self):
        return f"<function {self.declaration.name}>"


class NativeFunction:

    def __init__(self, name, arity, fn):
        self.name = name
        self.arity = arity
        self.fn = fn

    def call(self, interpreter, arguments):
        return self.fn(interpreter, arguments)

    def __str__(self):
        return f"<builtin {self.name}>"


class Interpreter:
    def __init__(self):
        self.globals = Environment()
        self.environment = self.globals
        self.active_game = None  # set while a game window is open
        self.install_builtins()

    def install_builtins(self):
        def register(name, arity, fn):
            self.globals.define(name, NativeFunction(name, arity, fn))

        def need_number(value, who):
            if isinstance(value, bool) or not isinstance(value, (int, float)):
                raise KidlangRuntimeError(f"'{who}' needs a number.")

        def need_whole(value, who):
            if isinstance(value, bool) or not isinstance(value, int):
                raise KidlangRuntimeError(f"'{who}' needs a whole number.")

        def need_text(value, who):
            if not isinstance(value, str):
                raise KidlangRuntimeError(f"'{who}' needs some text in quotes.")

        def tidy(value):
            if isinstance(value, float) and value.is_integer():
                return int(value)
            return value

        # math
        def _square(i, a):
            need_number(a[0], "square")
            return a[0] * a[0]

        def _cube(i, a):
            need_number(a[0], "cube")
            return a[0] * a[0] * a[0]

        def _half(i, a):
            need_number(a[0], "half")
            return tidy(a[0] / 2)

        # text
        def _shout(i, a):
            need_text(a[0], "shout")
            return a[0].upper()

        def _whisper(i, a):
            need_text(a[0], "whisper")
            return a[0].lower()

        def _copy(i, a):
            need_text(a[0], "copy")
            need_whole(a[1], "copy")
            if a[1] < 0:
                raise KidlangRuntimeError("'copy' can't repeat a negative number of times.")
            return a[0] * a[1]

        # random
        def _pick(i, a):
            need_whole(a[0], "pick")
            need_whole(a[1], "pick")
            low, high = a[0], a[1]
            if low > high:
                low, high = high, low
            return random.randint(low, high)

        def _flip(i, a):
            return "yes" if random.random() < 0.5 else "no"

        # input
        def _ask(i, a):
            need_text(a[0], "ask")
            try:
                return input(a[0])
            except EOFError:
                return ""

        def _ask_number(i, a):
            need_text(a[0], "ask_number")
            try:
                answer = input(a[0])
            except EOFError:
                answer = ""
            answer = answer.strip()
            try:
                if "." in answer:
                    return float(answer)
                return int(answer)
            except ValueError:
                raise KidlangRuntimeError(
                    f"'{answer}' is not a number. Please type a number."
                )

        # more math
        def _round(i, a):
            need_number(a[0], "round")
            return round(a[0])

        def _floor(i, a):
            need_number(a[0], "floor")
            return math.floor(a[0])

        def _ceiling(i, a):
            need_number(a[0], "ceiling")
            return math.ceil(a[0])

        def _abs(i, a):
            need_number(a[0], "abs")
            return abs(a[0])

        def _sqrt(i, a):
            need_number(a[0], "sqrt")
            if a[0] < 0:
                raise KidlangRuntimeError("'sqrt' can't take the root of a negative number.")
            return tidy(math.sqrt(a[0]))

        def _min(i, a):
            need_number(a[0], "min")
            need_number(a[1], "min")
            return a[0] if a[0] <= a[1] else a[1]

        def _max(i, a):
            need_number(a[0], "max")
            need_number(a[1], "max")
            return a[0] if a[0] >= a[1] else a[1]

        # angles are given in degrees (friendlier for game rotations)
        def _sin(i, a):
            need_number(a[0], "sin")
            return tidy(math.sin(math.radians(a[0])))

        def _cos(i, a):
            need_number(a[0], "cos")
            return tidy(math.cos(math.radians(a[0])))

        def _tan(i, a):
            need_number(a[0], "tan")
            return tidy(math.tan(math.radians(a[0])))

        # more text
        def _length(i, a):
            if not isinstance(a[0], (str, list, dict)):
                raise KidlangRuntimeError("'length' needs text, a list, or a dictionary.")
            return len(a[0])

        def _contains(i, a):
            if not isinstance(a[0], (str, list, dict)):
                raise KidlangRuntimeError("'contains' needs text, a list, or a dictionary.")
            if isinstance(a[0], str):
                need_text(a[1], "contains")
            return a[1] in a[0]

        def _find(i, a):
            need_text(a[0], "find")
            need_text(a[1], "find")
            return a[0].find(a[1])

        def _replace(i, a):
            need_text(a[0], "replace")
            need_text(a[1], "replace")
            need_text(a[2], "replace")
            return a[0].replace(a[1], a[2])

        def _split(i, a):
            need_text(a[0], "split")
            need_text(a[1], "split")
            if a[1] == "":
                raise KidlangRuntimeError("'split' needs a separator that is not empty.")
            return a[0].split(a[1])

        def _join(i, a):
            if not isinstance(a[0], list):
                raise KidlangRuntimeError("'join' needs a list first.")
            need_text(a[1], "join")
            return a[1].join(i.stringify(item) for item in a[0])

        # lists
        def _append(i, a):
            if not isinstance(a[0], list):
                raise KidlangRuntimeError("'append' needs a list first.")
            a[0].append(a[1])
            return a[0]

        def _pop(i, a):
            if not isinstance(a[0], list):
                raise KidlangRuntimeError("'pop' needs a list.")
            if not a[0]:
                raise KidlangRuntimeError("'pop' can't remove from an empty list.")
            return a[0].pop()

        # dictionaries / object-like data
        def _keys(i, a):
            if not isinstance(a[0], dict):
                raise KidlangRuntimeError("'keys' needs a dictionary.")
            return list(a[0].keys())

        def _values(i, a):
            if not isinstance(a[0], dict):
                raise KidlangRuntimeError("'values' needs a dictionary.")
            return list(a[0].values())

        def _has(i, a):
            if not isinstance(a[0], dict):
                raise KidlangRuntimeError("'has' needs a dictionary first.")
            i.check_key(a[1])
            return a[1] in a[0]

        def _remove(i, a):
            collection = a[0]
            if isinstance(collection, list):
                need_whole(a[1], "remove")
                if a[1] < 0 or a[1] >= len(collection):
                    raise KidlangRuntimeError("That list index is outside the list.")
                return collection.pop(a[1])
            if isinstance(collection, dict):
                i.check_key(a[1])
                if a[1] not in collection:
                    raise KidlangRuntimeError("That dictionary key doesn't exist.")
                return collection.pop(a[1])
            raise KidlangRuntimeError("'remove' needs a list or dictionary first.")

        # file input/output
        def _read_file(i, a):
            need_text(a[0], "read_file")
            try:
                with open(a[0], "r", encoding="utf-8") as file:
                    return file.read()
            except OSError as err:
                raise KidlangRuntimeError(f"Couldn't read file '{a[0]}': {err.strerror}.")

        def _write_file(i, a):
            need_text(a[0], "write_file")
            try:
                with open(a[0], "w", encoding="utf-8") as file:
                    file.write(i.stringify(a[1]))
                return True
            except OSError as err:
                raise KidlangRuntimeError(f"Couldn't write file '{a[0]}': {err.strerror}.")

        def _append_file(i, a):
            need_text(a[0], "append_file")
            try:
                with open(a[0], "a", encoding="utf-8") as file:
                    file.write(i.stringify(a[1]))
                return True
            except OSError as err:
                raise KidlangRuntimeError(f"Couldn't append to file '{a[0]}': {err.strerror}.")

        def _file_exists(i, a):
            need_text(a[0], "file_exists")
            return os.path.isfile(a[0])

        # internet / networking (uses Python's built-in urllib, no extra install)
        def _fetch_bytes(url, who):
            need_text(url, who)
            if not (url.startswith("http://") or url.startswith("https://")):
                raise KidlangRuntimeError(
                    f"'{who}' needs a web address starting with http:// or https://."
                )
            request = urllib.request.Request(url, headers={"User-Agent": "Kidlang"})
            try:
                with urllib.request.urlopen(request, timeout=15) as response:
                    return response.read()
            except urllib.error.HTTPError as err:
                raise KidlangRuntimeError(
                    f"The website said no (error {err.code}) for '{url}'."
                )
            except urllib.error.URLError as err:
                raise KidlangRuntimeError(
                    f"Couldn't reach '{url}'. Are you connected to the internet?"
                )
            except Exception:
                raise KidlangRuntimeError(f"Something went wrong getting '{url}'.")

        def _get_url(i, a):
            return _fetch_bytes(a[0], "get_url").decode("utf-8", errors="replace")

        def _get_json(i, a):
            text = _fetch_bytes(a[0], "get_json").decode("utf-8", errors="replace")
            try:
                return json.loads(text)
            except ValueError:
                raise KidlangRuntimeError(
                    f"The page at '{a[0]}' didn't contain valid JSON data."
                )

        def _download(i, a):
            data = _fetch_bytes(a[0], "download")
            need_text(a[1], "download")
            try:
                with open(a[1], "wb") as file:
                    file.write(data)
                return True
            except OSError as err:
                raise KidlangRuntimeError(
                    f"Couldn't save to file '{a[1]}': {err.strerror}."
                )

        register("square", 1, _square)
        register("cube", 1, _cube)
        register("half", 1, _half)
        register("shout", 1, _shout)
        register("whisper", 1, _whisper)
        register("copy", 2, _copy)
        register("pick", 2, _pick)
        register("flip", 0, _flip)
        register("ask", 1, _ask)
        register("ask_number", 1, _ask_number)
        register("round", 1, _round)
        register("floor", 1, _floor)
        register("ceiling", 1, _ceiling)
        register("abs", 1, _abs)
        register("sqrt", 1, _sqrt)
        register("min", 2, _min)
        register("max", 2, _max)
        register("sin", 1, _sin)
        register("cos", 1, _cos)
        register("tan", 1, _tan)
        register("length", 1, _length)
        register("contains", 2, _contains)
        register("find", 2, _find)
        register("replace", 3, _replace)
        register("split", 2, _split)
        register("join", 2, _join)
        register("append", 2, _append)
        register("pop", 1, _pop)
        register("keys", 1, _keys)
        register("values", 1, _values)
        register("has", 2, _has)
        register("remove", 2, _remove)
        register("read_file", 1, _read_file)
        register("write_file", 2, _write_file)
        register("append_file", 2, _append_file)
        register("file_exists", 1, _file_exists)
        register("get_url", 1, _get_url)
        register("get_json", 1, _get_json)
        register("download", 2, _download)

    def interpret(self, program: Program):
        try:
            for statement in program.statements:
                self.execute(statement)
        except KidlangRuntimeError as err:
            print(f"Uh oh! {err.message}", file=sys.stderr)
        except ReturnSignal:
            print(
                "Uh oh! 'give back' only works inside a function.",
                file=sys.stderr,
            )
    def execute(self, stmt):
        if isinstance(stmt, VarDeclaration):
            value = None
            if stmt.initializer is not None:
                value = self.evaluate(stmt.initializer)
            self.environment.define(stmt.name, value)

        elif isinstance(stmt, SayStatement):
            if stmt.x is None:
                # plain say -> print to the console
                print(self.stringify(self.evaluate(stmt.expression)))
            elif self.active_game is not None:
                # styled say while a game is open -> draw a label on the window
                self.active_game.add_text(
                    self.stringify(self.evaluate(stmt.expression)),
                    self.evaluate(stmt.x),
                    self.evaluate(stmt.y),
                    color=self.evaluate(stmt.color) if stmt.color is not None else None,
                    size=self.evaluate(stmt.size) if stmt.size is not None else None,
                    font=self.evaluate(stmt.font) if stmt.font is not None else None,
                )
            else:
                # styled say with no game window -> just print the text
                print(self.stringify(self.evaluate(stmt.expression)))

        elif isinstance(stmt, ExpressionStatement):
            self.evaluate(stmt.expression)

        elif isinstance(stmt, Block):
            self.execute_block(stmt.statements, Environment(self.environment))

        elif isinstance(stmt, IfStatement):
            if self.is_truthy(self.evaluate(stmt.condition)):
                self.execute(stmt.then_branch)
            elif stmt.else_branch is not None:
                self.execute(stmt.else_branch)

        elif isinstance(stmt, WhileStatement):
            while self.is_truthy(self.evaluate(stmt.condition)):
                self.execute(stmt.body)

        elif isinstance(stmt, RepeatStatement):
            count = self.evaluate(stmt.count)
            if not isinstance(count, int) or isinstance(count, bool):
                raise KidlangRuntimeError(
                    "'repeat ... times' needs a whole number to count."
                )
            for _ in range(count):
                self.execute(stmt.body)

        elif isinstance(stmt, FunctionDeclaration):
            self.environment.define(stmt.name, KidFunction(stmt, self.environment))

        elif isinstance(stmt, ReturnStatement):
            value = None
            if stmt.value is not None:
                value = self.evaluate(stmt.value)
            raise ReturnSignal(value)

        elif isinstance(stmt, PlayStatement):
            from compiler.stdlib.sound import sound
            filename = self.evaluate(stmt.filename)
            volume = self.evaluate(stmt.volume) if stmt.volume is not None else 100
            sound.play(filename, volume=volume, loop=stmt.loop)

        elif isinstance(stmt, StopSoundStatement):
            from compiler.stdlib.sound import sound
            sound.stop()

        elif isinstance(stmt, BeepStatement):
            from compiler.stdlib.sound import sound
            frequency = self.evaluate(stmt.frequency)
            duration = self.evaluate(stmt.duration) if stmt.duration is not None else 0.5
            if isinstance(frequency, str):
                sound.play_note(frequency, duration)
            else:
                sound.beep(frequency, duration)

        elif isinstance(stmt, PlayNoteStatement):
            from compiler.stdlib.sound import sound
            note = self.evaluate(stmt.note)
            duration = self.evaluate(stmt.duration) if stmt.duration is not None else 0.5
            sound.play_note(note, duration)

        elif isinstance(stmt, RecordStatement):
            from compiler.stdlib.sound import sound
            seconds = self.evaluate(stmt.seconds)
            filename = self.evaluate(stmt.save_as) if stmt.save_as is not None else "recording.wav"
            sound.record(seconds, filename)

        elif isinstance(stmt, WindowDeclaration):
            self.run_game(stmt)

        elif isinstance(stmt, (SpriteDeclaration, CollisionRule, BackgroundStatement,
                               MoveStatement, SpeedStatement, BounceStatement)):
            raise KidlangRuntimeError(
                "That command only works inside a 'make window ...:  ...  end'."
            )

        else:
            raise KidlangRuntimeError(
                f"I don't know how to run a {type(stmt).__name__}."
            )

    # -- game ---------------------------------------------------------------
    def run_game(self, node):
        background = "black"
        sprites = []
        collisions = []
        labels = []
        for item in node.body:
            if isinstance(item, BackgroundStatement):
                background = self.evaluate(item.color)
            elif isinstance(item, SpriteDeclaration):
                sprites.append(self.build_sprite(item))
            elif isinstance(item, CollisionRule):
                collisions.append(
                    {"a": item.sprite_a, "b": item.sprite_b, "body": item.body}
                )
            elif isinstance(item, SayStatement) and item.x is not None:
                labels.append(
                    {
                        # keep the text expression so the label updates every
                        # frame (great for showing a live score)
                        "text_expr": item.expression,
                        "x": self.evaluate(item.x),
                        "y": self.evaluate(item.y),
                        "color": self.evaluate(item.color) if item.color is not None else None,
                        "size": self.evaluate(item.size) if item.size is not None else None,
                        "font": self.evaluate(item.font) if item.font is not None else None,
                    }
                )

        from compiler.interpreter.game import run_game_window

        def set_active_game(game):
            self.active_game = game

        run_game_window(
            self.evaluate(node.width),
            self.evaluate(node.height),
            self.evaluate(node.title),
            background,
            sprites,
            collisions,
            self.run_game_body,
            label_configs=labels,
            text_for=lambda expr: self.stringify(self.evaluate(expr)),
            on_ready=set_active_game,
        )

    def run_game_body(self, statements):
        # Runs a 'when ... hits ...' body during the game loop. Errors are
        # reported but don't crash the whole game.
        try:
            self.execute_block(statements, self.globals)
        except KidlangRuntimeError as err:
            print(f"Uh oh! {err.message}", file=sys.stderr)
        except ReturnSignal:
            pass

    def build_sprite(self, node):
        config = {
            "name": node.name,
            "image": self.evaluate(node.image),
            "x": self.evaluate(node.x),
            "y": self.evaluate(node.y),
            "speed": 0,
            "controls": None,
            "bounce": False,
        }
        for behavior in node.behaviors:
            if isinstance(behavior, SpeedStatement):
                config["speed"] = self.evaluate(behavior.value)
            elif isinstance(behavior, MoveStatement):
                config["controls"] = behavior.mode
            elif isinstance(behavior, BounceStatement):
                config["bounce"] = True
        return config

    def execute_block(self, statements, env):
        previous = self.environment
        self.environment = env
        try:
            for statement in statements:
                self.execute(statement)
        finally:
            self.environment = previous

    def evaluate(self, expr):
        if isinstance(expr, Literal):
            return expr.value

        if isinstance(expr, Grouping):
            return self.evaluate(expr.expression)

        if isinstance(expr, Variable):
            return self.environment.get(expr.name)

        if isinstance(expr, Assignment):
            value = self.evaluate(expr.value)
            if isinstance(expr.target, Variable):
                self.environment.assign(expr.target.name, value)
            elif isinstance(expr.target, Get):
                self.assign_property(expr.target, value)
            elif isinstance(expr.target, Index):
                self.assign_index(expr.target, value)
            else:
                raise KidlangRuntimeError("You can only change a variable, property, or list item.")
            return value

        if isinstance(expr, ListLiteral):
            return [self.evaluate(element) for element in expr.elements]

        if isinstance(expr, DictLiteral):
            result = {}
            for key_expr, value_expr in expr.entries:
                key = self.evaluate(key_expr)
                self.check_key(key)
                result[key] = self.evaluate(value_expr)
            return result

        if isinstance(expr, Unary):
            return self.eval_unary(expr)

        if isinstance(expr, LogicOr):
            left = self.evaluate(expr.left)
            if self.is_truthy(left):
                return left
            return self.evaluate(expr.right)

        if isinstance(expr, LogicAnd):
            left = self.evaluate(expr.left)
            if not self.is_truthy(left):
                return left
            return self.evaluate(expr.right)

        if isinstance(expr, (Term, Factor, Power, Comparison, Equality)):
            return self.eval_binary(expr)

        if isinstance(expr, Call):
            return self.eval_call(expr)

        if isinstance(expr, Get):
            return self.get_property(self.evaluate(expr.obj), expr.name)

        if isinstance(expr, Index):
            return self.get_index(self.evaluate(expr.obj), self.evaluate(expr.index))

        raise KidlangRuntimeError(
            f"I don't know how to work out a {type(expr).__name__}."
        )

    def eval_unary(self, expr):
        right = self.evaluate(expr.right)
        op = expr.operator.type
        if op == TokenType.MINUS:
            self.check_number(right)
            return -right
        if op in (TokenType.NOT, TokenType.NOT_KW):
            return not self.is_truthy(right)
        raise KidlangRuntimeError(f"Unknown unary operator '{expr.operator.lexeme}'.")

    def eval_binary(self, expr):
        left = self.evaluate(expr.left)
        right = self.evaluate(expr.right)
        op = expr.operator.type

        if op == TokenType.PLUS:
            if isinstance(left, str) or isinstance(right, str):
                return self.stringify(left) + self.stringify(right)
            self.check_numbers(left, right)
            return left + right
        if op == TokenType.MINUS:
            self.check_numbers(left, right)
            return left - right
        if op == TokenType.MULTIPLY:
            self.check_numbers(left, right)
            return left * right
        if op == TokenType.DIVIDE:
            self.check_numbers(left, right)
            if right == 0:
                raise KidlangRuntimeError("You can't divide by zero.")
            result = left / right
            if isinstance(left, int) and isinstance(right, int) and result.is_integer():
                return int(result)
            return result
        if op == TokenType.MODULO:
            self.check_numbers(left, right)
            if right == 0:
                raise KidlangRuntimeError("You can't divide by zero.")
            return left % right
        if op == TokenType.POWER:
            self.check_numbers(left, right)
            return left ** right

        if op == TokenType.GREATER_THAN:
            self.check_numbers(left, right)
            return left > right
        if op == TokenType.GREATER_EQUAL:
            self.check_numbers(left, right)
            return left >= right
        if op == TokenType.LESS_THAN:
            self.check_numbers(left, right)
            return left < right
        if op == TokenType.LESS_EQUAL:
            self.check_numbers(left, right)
            return left <= right

        if op == TokenType.EQUAL:
            return left == right
        if op == TokenType.NOT_EQUAL:
            return left != right

        raise KidlangRuntimeError(f"Unknown operator '{expr.operator.lexeme}'.")

    def eval_call(self, expr):
        callee = self.evaluate(expr.callee)
        arguments = [self.evaluate(arg) for arg in expr.arguments]

        if not isinstance(callee, (KidFunction, NativeFunction)):
            raise KidlangRuntimeError("You can only call functions.")
        if len(arguments) != callee.arity:
            raise KidlangRuntimeError(
                f"'{callee.name}' wants {callee.arity} thing(s) "
                f"but got {len(arguments)}."
            )
        return callee.call(self, arguments)

    def get_property(self, obj, name):
        if isinstance(obj, dict):
            if name in obj:
                return obj[name]
            raise KidlangRuntimeError(f"That dictionary has no '{name}' property.")
        if isinstance(obj, (list, str)) and name == "length":
            return len(obj)
        raise KidlangRuntimeError("Only dictionaries have properties right now.")

    def assign_property(self, target, value):
        obj = self.evaluate(target.obj)
        if not isinstance(obj, dict):
            raise KidlangRuntimeError("Only dictionary properties can be changed.")
        obj[target.name] = value

    def get_index(self, obj, index):
        if isinstance(obj, (list, str)):
            self.check_list_index(index)
            if index < 0 or index >= len(obj):
                raise KidlangRuntimeError("That list index is outside the list.")
            return obj[index]
        if isinstance(obj, dict):
            self.check_key(index)
            if index not in obj:
                raise KidlangRuntimeError("That dictionary key doesn't exist.")
            return obj[index]
        raise KidlangRuntimeError("Only lists, text, and dictionaries can use [index].")

    def assign_index(self, target, value):
        obj = self.evaluate(target.obj)
        index = self.evaluate(target.index)
        if isinstance(obj, list):
            self.check_list_index(index)
            if index < 0 or index >= len(obj):
                raise KidlangRuntimeError("That list index is outside the list.")
            obj[index] = value
            return
        if isinstance(obj, dict):
            self.check_key(index)
            obj[index] = value
            return
        raise KidlangRuntimeError("Only lists and dictionaries can be changed with [index].")

    def is_truthy(self, value):
        return value is not None and value is not False

    def check_number(self, value):
        if isinstance(value, bool) or not isinstance(value, (int, float)):
            raise KidlangRuntimeError("This only works with numbers.")

    def check_numbers(self, left, right):
        self.check_number(left)
        self.check_number(right)

    def check_list_index(self, value):
        if isinstance(value, bool) or not isinstance(value, int):
            raise KidlangRuntimeError("List indexes need whole numbers like 0, 1, or 2.")

    def check_key(self, value):
        if not isinstance(value, (str, int, float, bool)) and value is not None:
            raise KidlangRuntimeError("Dictionary keys need simple values like text or numbers.")

    def stringify(self, value):
        if value is None:
            return "nil"
        if value is True:
            return "true"
        if value is False:
            return "false"
        if isinstance(value, float) and value.is_integer():
            return str(int(value))
        if isinstance(value, list):
            return "[" + ", ".join(self.stringify(item) for item in value) + "]"
        if isinstance(value, dict):
            parts = []
            for key, item in value.items():
                parts.append(f"{self.stringify(key)}: {self.stringify(item)}")
            return "{" + ", ".join(parts) + "}"
        return str(value)
