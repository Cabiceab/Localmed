from localmed.modules import discover_modules
from localmed.paths import modules_dir


def test_discover_three_modules():
    modules = discover_modules(modules_dir())
    assert set(modules) >= {"medicina-interna", "cirugia-general", "radiologia", "pediatria", "ginecologia_obstetricia"}
    for module in modules.values():
        assert module.input_schema
        assert module.output_schema
        assert module.prompts.get("system")
        assert module.rules.get("rules")
