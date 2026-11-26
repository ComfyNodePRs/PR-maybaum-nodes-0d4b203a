// Marks the image inputs a model does not use or needs, see sockets.py.
// The suffix is saved with the workflow, so it is stripped before a new one is added.
const SUFFIX = { unused: " (not used)", required: " (required)" };
const MARK = / \((not used|required)\)$/;

export function markInputs(node, uses) {
    node.maybaumInputs = uses;
    for (const slot of node.inputs ?? []) {
        const base = (slot.label ?? slot.localized_name ?? slot.name).replace(MARK, "");
        const use = uses?.[slot.name.split(".")[0]];
        slot.label = base + (SUFFIX[use] ?? "");
    }
    node.setDirtyCanvas(true, true);
}
