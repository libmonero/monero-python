#!/usr/bin/env python3
"""Lints the bindings of the installed module with pybind11-stubgen.

pybind11 writes the signature of every function it binds in the docstring of the function, and stubgen turns
those into stubs. What it can not make sense of is what is wrong with the bindings: a C++ type that leaked into
a docstring because it is not registered, a default value that is only a repr like <MoneroNetworkType.MAINNET: 0>
(py::arg_v gives it a text), a name that does not resolve.

This fails on an error or a warning of stubgen, and on a public function with parameters that have no name (arg0,
arg1, ...): a py::arg is missing in the binding, so the function can not be called with keywords and its docs say
nothing about the parameter. The special methods are left out, pybind11 names those of the containers it binds
itself, and so are the setters of the properties.

The stubs of the package, in src/<module>, are written by hand: they give the docs and the types that the module can not.
This also fails where they differ from the signatures of the module: a class or a member that only one of them has, other
names or types of parameters, also of the constructors, or another return type. A type of the stubs can be None when the one of the module can not
say it, as the one of a shared pointer, and a parameter can be the type that the binding converts: a sequence for a vector
and bytes for a string.

    pip install pybind11-stubgen
    bin/lint_bindings.py [module]      # monero, which has to be installed or on the path
"""
import ast
import re
import subprocess
import sys
import tempfile
from pathlib import Path


def unnamed_parameters(tree: ast.AST) -> list[str]:
    """The public functions of a stub that have parameters named by pybind11: ['Class.function(arg0)', ...]"""
    found: list[str] = []

    def visit(node: ast.AST, owner: str) -> None:
        for child in ast.iter_child_nodes(node):
            if isinstance(child, ast.ClassDef):
                visit(child, child.name)
            elif isinstance(child, (ast.FunctionDef, ast.AsyncFunctionDef)):
                if child.name.startswith('_'):
                    continue
                if any(isinstance(d, ast.Attribute) and d.attr == 'setter' for d in child.decorator_list):
                    continue
                args = child.args
                names = [a.arg for a in args.posonlyargs + args.args + args.kwonlyargs]
                unnamed = [n for n in names if re.fullmatch(r'arg\d+', n)]
                if unnamed:
                    found.append('%s.%s(%s)' % (owner, child.name, ', '.join(unnamed)))

    visit(tree, 'module')
    return sorted(set(found))


# the names that python gives to the containers bound by the module, which the stubs write as the types of python
ELEMENT_TYPES = {'String': 'str', 'Int': 'int', 'Uint8': 'int', 'Uint32': 'int', 'Uint64': 'int'}

# the members that a stub has and the module does not declare: the attributes that a class of python sets in its __init__
INSTANCE_ATTRIBUTES = {('MoneroRpcError', 'code')}

Signature = tuple[tuple[str, ...], int]
"""The names of the parameters of a function, and how many of them are required"""


class Member:
    """A function, a property or a constant of a class, with all of its overloads"""

    def __init__(self) -> None:
        self.signatures: list[Signature] = []
        self.types: set[str] = set()
        # the types of each parameter, of all the overloads that have it
        self.params: dict[str, set[str]] = {}
        # the parameters that a call can give only by name, of each overload that has some
        self.keywords: set[tuple[str, ...]] = set()

    def calls(self) -> set[tuple[str, ...]]:
        """The parameters that a call can give: the required ones and any number of the optional ones that follow them"""
        return {names[:count] for names, required in self.signatures for count in range(required, len(names) + 1)}


def type_members(node: ast.expr) -> set[str]:
    """The types of an annotation, written the same way for the stubs and the module: Optional[VectorX] -> {'list[X]', 'None'}"""
    if isinstance(node, ast.Constant):
        return {'None'} if node.value is None else type_members(ast.parse(str(node.value), mode='eval').body)
    if isinstance(node, ast.BinOp) and isinstance(node.op, ast.BitOr):
        return type_members(node.left) | type_members(node.right)
    if isinstance(node, ast.Subscript):
        outer = ast.unparse(node.value).split('.')[-1]
        if outer == 'Optional':
            return type_members(node.slice) | {'None'}
        if outer in ('ClassVar', 'Final'):
            return type_members(node.slice)
        args = node.slice.elts if isinstance(node.slice, ast.Tuple) else [node.slice]
        inner = [' | '.join(sorted(type_members(a))) for a in args]
        if outer == 'dict' and inner == ['object', 'object']:
            return {'dict'}
        return {'%s[%s]' % (outer.lower() if outer in ('List', 'Set', 'Dict') else outer, ', '.join(inner))}
    name = ast.unparse(node).split('.')[-1]
    if name == 'Any':
        return {'object'}
    if name.startswith('Vector'):
        element = name[len('Vector'):]
        if element.endswith('Ptr'):
            element = element[:-len('Ptr')]
        return {'list[%s]' % ELEMENT_TYPES.get(element, element)}
    # the name that pybind11 gives to the element of a vector of shared pointers
    if name.endswith('Ptr'):
        name = name[:-len('Ptr')]
    return {ELEMENT_TYPES.get(name, name)}


def read_classes(files: list[Path]) -> dict[str, dict[str, Member]]:
    """The public members of the classes of the stubs, by class and name"""
    classes: dict[str, dict[str, Member]] = {}
    for file in files:
        for node in ast.parse(file.read_text()).body:
            if not isinstance(node, ast.ClassDef):
                continue
            members = classes.setdefault(node.name, {})
            is_enum = any('Enum' in ast.unparse(base) for base in node.bases)
            for child in node.body:
                if isinstance(child, ast.AnnAssign) and isinstance(child.target, ast.Name):
                    name = child.target.id
                    member = members.setdefault(name, Member())
                    if not is_enum:
                        member.types |= type_members(child.annotation)
                elif isinstance(child, ast.Assign) and isinstance(child.targets[0], ast.Name):
                    name = child.targets[0].id
                    members.setdefault(name, Member())
                elif isinstance(child, ast.FunctionDef):
                    name = child.name
                    decorators = [ast.unparse(d).split('.')[-1] for d in child.decorator_list]
                    if (name.startswith('_') and name != '__init__') or 'setter' in decorators:
                        continue
                    member = members.setdefault(name, Member())
                    if child.returns is not None and name != '__init__':
                        member.types |= type_members(child.returns)
                    if 'property' not in decorators:
                        args = child.args.posonlyargs + child.args.args
                        if 'staticmethod' not in decorators:
                            args = args[1:]
                        if child.args.kwonlyargs:
                            member.keywords.add(tuple(sorted(a.arg for a in child.args.kwonlyargs)))
                        for a in args + child.args.kwonlyargs:
                            if a.annotation is not None:
                                member.params.setdefault(a.arg, set()).update(type_members(a.annotation))
                        names = tuple(a.arg for a in args)
                        member.signatures.append((names, len(names) - len(child.args.defaults)))
            for name in [n for n in members if n.startswith('_') and n != '__init__']:
                del members[name]
    return classes


def same_types(module_types: set[str], stub_types: set[str]) -> bool:
    """Whether the types of the stubs are the ones of the module: "X | None" can be the "X" of the module, "None" alone is
    another type"""
    if 'None' not in module_types and len(stub_types) > 1:
        stub_types = stub_types - {'None'}
    return module_types == stub_types


def converted_type(stub_type: str, module_types: set[str]) -> str:
    """The type of the module that takes an argument of a type of the stubs"""
    if stub_type == 'bytes' and 'str' in module_types:
        return 'str'
    return re.sub(r'^Sequence\[', 'list[', stub_type)


def stub_differences(module_files: list[Path], stub_files: list[Path]) -> list[str]:
    """Where the stubs written by hand differ from the ones that stubgen writes from the module"""
    module = read_classes(module_files)
    stubs = read_classes(stub_files)
    # the vectors and the maps that the module binds are the lists and the dicts of the stubs
    module = {name: members for name, members in module.items() if not name.startswith('Vector') and not name.endswith('Map')}

    found = ['%s is not in the stubs' % name for name in sorted(set(module) - set(stubs))]
    found += ['%s is not in the module' % name for name in sorted(set(stubs) - set(module))]
    for owner in sorted(set(module) & set(stubs)):
        bound, written = module[owner], stubs[owner]
        # the members of an enum of the stubs come from its base
        is_enum = 'value' in bound and 'value' not in written and '__int__' not in written and owner.endswith(('Type', 'Status', 'Priority'))
        for name in sorted(set(bound) | set(written)):
            member = '%s.%s' % (owner, name)
            if (owner, name) in INSTANCE_ATTRIBUTES or (is_enum and name in ('name', 'value', '__init__')):
                continue
            if name not in written:
                found.append('%s is not in the stubs' % member)
            elif name not in bound:
                found.append('%s is not in the module' % member)
            else:
                module_calls, stub_calls = bound[name].calls(), written[name].calls()
                if module_calls != stub_calls:
                    found.append('%s takes %s in the module and %s in the stubs' % (member, sorted(module_calls - stub_calls),
                                                                                  sorted(stub_calls - module_calls)))
                if bound[name].keywords != written[name].keywords:
                    found.append('%s takes by name only %s in the module and %s in the stubs' % (
                        member, sorted(bound[name].keywords - written[name].keywords), sorted(written[name].keywords - bound[name].keywords)))
                module_types, stub_types = bound[name].types, written[name].types
                if module_types and stub_types and not same_types(module_types, stub_types):
                    found.append('%s returns %s in the module and %s in the stubs' % (member, sorted(module_types), sorted(stub_types)))
                for param in sorted(set(bound[name].params) & set(written[name].params)):
                    module_types = bound[name].params[param]
                    stub_types = {converted_type(t, module_types) for t in written[name].params[param]}
                    if not same_types(module_types, stub_types):
                        found.append('%s(%s) is %s in the module and %s in the stubs' % (member, param, sorted(module_types),
                                                                                         sorted(stub_types)))
    return found


def main() -> int:
    module = sys.argv[1] if len(sys.argv) > 1 else 'monero'
    ok = True
    with tempfile.TemporaryDirectory() as out:
        run = subprocess.run([sys.executable, '-m', 'pybind11_stubgen', module, '-o', out, '--exit-code'],
                             stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True)
        if run.stdout.strip():
            print(run.stdout.strip())
        if run.returncode != 0:
            print('::error::pybind11-stubgen found errors in the bindings of %s' % module)
            ok = False
        elif '[WARNING]' in run.stdout:
            print('::error::pybind11-stubgen warns about the bindings of %s' % module)
            ok = False

        # no stubs are written when stubgen finds errors
        stubs = sorted(Path(out).rglob('*.pyi'))
        offenders: list[str] = []
        for stub in stubs:
            offenders += unnamed_parameters(ast.parse(stub.read_text()))
        if offenders:
            print('Public functions with parameters that have no name, add a py::arg to their binding:')
            for o in offenders:
                print('  ' + o)
            print('::error::%d public functions of %s have unnamed parameters' % (len(offenders), module))
            ok = False
        elif stubs:
            print('%d stub files generated, no unnamed parameters' % len(stubs))

        written = sorted((Path(__file__).resolve().parent.parent / 'src' / module).glob('*.pyi'))
        if stubs and written:
            differences = stub_differences(stubs, written)
            if differences:
                print('Stubs that differ from the module:')
                for d in differences:
                    print('  ' + d)
                print('::error::%d differences between the stubs and the bindings of %s' % (len(differences), module))
                ok = False
            else:
                print('%d stubs of the package match the module' % len(written))
    return 0 if ok else 1


if __name__ == '__main__':
    sys.exit(main())
