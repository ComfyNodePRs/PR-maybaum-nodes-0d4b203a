# Which image inputs of a node a model uses: {input: "required" | "optional" | "unused"}.
# Inputs a provider says nothing about are missing and never checked.


def linked(input_types):
    """Names of the connected node inputs. Autogrow inputs count under their group name."""
    return {name.split(".")[0] for name in input_types or {}}


def check(model, uses, connected):
    for name, use in uses.items():
        if use == "unused" and name in connected:
            usable = ", ".join(n for n, u in uses.items() if u != "unused") or "none"
            return f"Model '{model}' takes no {name}. Disconnect it or pick another model. Inputs this model uses: {usable}."
        if use == "required" and name not in connected:
            return f"Model '{model}' needs {name}. Connect it."
    return True
