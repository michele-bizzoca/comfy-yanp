import { app } from "../../scripts/app.js";

const IDENTITY = "Built-in: Identity";

app.registerExtension({
    name: "yanp.smart_scale.identity",

    beforeRegisterNodeDef(nodeType, nodeData) {
        if (nodeData.name !== "YANP_SmartScale") return;

        const onNodeCreated = nodeType.prototype.onNodeCreated;
        const onConfigure = nodeType.prototype.onConfigure;
        const watchedModels = new WeakSet();
        const watchedFields = new WeakSet();
        const lockedFields = new WeakMap();

        function findWidget(node, key, label) {
            return node.widgets?.find((widget) => widget.name === key || widget.name === label);
        }

        function sync(node, selected) {
            const model = findWidget(node, "model_name", "Model");
            if (!model) return;
            const identity = (selected ?? model.value) === IDENTITY;

            for (const [key, label, fixed] of [["choice", "Mode", "Factor"], ["value_1", "Value", 1]]) {
                const widget = findWidget(node, key, label);
                if (!widget) continue;

                if (!watchedFields.has(widget)) {
                    const callback = widget.callback;
                    const serializeValue = widget.serializeValue;
                    widget.callback = function (...args) {
                        if (lockedFields.has(widget)) {
                            this.value = fixed;
                            return;
                        }
                        return callback?.apply(this, args);
                    };
                    widget.serializeValue = function (...args) {
                        if (lockedFields.has(widget)) return fixed;
                        return typeof serializeValue === "function"
                            ? serializeValue.apply(this, args)
                            : this.value;
                    };
                    watchedFields.add(widget);
                }

                if (identity) {
                    if (!lockedFields.has(widget)) {
                        lockedFields.set(widget, [widget.disabled, widget.options?.disabled]);
                    }
                    widget.value = fixed;
                    widget.disabled = true;
                    if (widget.options) widget.options.disabled = true;
                } else if (lockedFields.has(widget)) {
                    const [disabled, optionDisabled] = lockedFields.get(widget);
                    lockedFields.delete(widget);
                    widget.disabled = disabled;
                    if (widget.options) widget.options.disabled = optionDisabled;
                }
            }

            node.setDirtyCanvas?.(true, true);
            app.graph?.setDirtyCanvas?.(true, true);
        }

        function initialize(node) {
            const model = findWidget(node, "model_name", "Model");
            if (model && !watchedModels.has(model)) {
                const callback = model.callback;
                model.callback = function (selected, ...args) {
                    const result = callback?.call(this, selected, ...args);
                    sync(node, selected);
                    return result;
                };
                watchedModels.add(model);
            }
            sync(node);
        }

        nodeType.prototype.onNodeCreated = function (...args) {
            const result = onNodeCreated?.apply(this, args);
            initialize(this);
            return result;
        };

        nodeType.prototype.onConfigure = function (...args) {
            const result = onConfigure?.apply(this, args);
            initialize(this);
            return result;
        };
    },
});
