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

// Cost on the node: the estimate for the current settings, and after a run what that run cost.
export function addCostBadge(node) {
    node.badges.push(() => {
        const text = [node.maybaumCost, node.maybaumLastCost && `last run ${node.maybaumLastCost}`].filter(Boolean).join(" · ");
        return new LGraphBadge({ text, bgColor: "#35553a", fgColor: "#ffffff" });
    });
    const onExecuted = node.onExecuted;
    node.onExecuted = function (output) {
        const result = onExecuted?.apply(this, arguments);
        node.maybaumLastCost = output?.maybaum_cost?.[0] ?? "";
        node.setDirtyCanvas(true, true);
        return result;
    };
}
