import { app } from "../../scripts/app.js";
import { api } from "../../scripts/api.js";

app.registerExtension({
    name: "yanp.loraLoader",

    async beforeRegisterNodeDef(nodeType, nodeData) {
        if (nodeData.name !== "YANPLoraLoader") return;

        const onNodeCreated = nodeType.prototype.onNodeCreated;
        const onConfigure = nodeType.prototype.onConfigure;
        const onSerialize = nodeType.prototype.onSerialize;
        const onConnectionsChange = nodeType.prototype.onConnectionsChange;
        const MAX_PAIRS = 8;

        nodeType.prototype.onNodeCreated = function () {
            const result = onNodeCreated?.apply(this, arguments);

            const hideLoraData = () => {
                const dataWidget = this.widgets?.find(
                    widget => widget.name === "loraData"
                );

                if (!dataWidget) return;

                // Keep the backend value serializable, but hide its UI on both
                // legacy canvas widgets and the current Vue/widget renderer.
                dataWidget.hidden = true;
                dataWidget.options = dataWidget.options || {};
                dataWidget.options.hidden = true;
                dataWidget.options.serialize = true;
                // Read the current row values at API-prompt serialization;
                // do not rely on every renderer invoking its callbacks.
                dataWidget.serializeValue = () => this._yanpGetLoraState
                    ? JSON.stringify(this._yanpGetLoraState())
                    : dataWidget.value;
                dataWidget.computeSize = () => [0, -4];

                for (const key of ["element", "inputEl"]) {
                    const element = dataWidget[key];
                    if (element?.style) element.style.display = "none";
                }

                this._yanpLoraDataWidget = dataWidget;
            };

            hideLoraData();

            requestAnimationFrame(() => {
                hideLoraData();
                this.setDirtyCanvas?.(true, true);
                app.graph?.setDirtyCanvas?.(true, true);
            });

            this._yanpLoraRows = [];
            this._yanpLoraNames = [];
            this._yanpLoraSerial = 0;

            // Show one spare pair. Connecting its input OR output reveals the next.
            // Disconnecting unused trailing pairs hides them again (max 8).
            this._yanpPairCount = 1;
            this._yanpRestoringPairs = false;
            this._yanpPairsUpdateScheduled = false;
            // The Python backend advertises eight output slots. Hide unused
            // sockets on BOTH sides without touching unrelated inputs/widgets.
            for (let n = MAX_PAIRS; n > 1; n--) {
                const name = `text_${n}`;
                const inputIndex = this.inputs?.findIndex(s => s.name === name) ?? -1;
                const outputIndex = this.outputs?.findIndex(s => s.name === name) ?? -1;
                if (inputIndex >= 0) this.removeInput(inputIndex);
                if (outputIndex >= 0) this.removeOutput(outputIndex);
            }

            const fitMinimumHeight = (initial = false) => {
                const calculated = this.computeSize?.();
                if (!calculated) return;
                const current = this.size ?? calculated;
                // Fit the initially created node once. Afterwards preserve any
                // user resize, including during unrelated undo/redo operations.
                // Only grow if newly added sockets need more room.
                const width = Math.max(current[0], calculated[0]);
                const height = initial ? calculated[1] : Math.max(current[1], calculated[1]);
                if (width !== current[0] || height !== current[1]) {
                    this.setSize?.([width, height]);
                    this.setDirtyCanvas?.(true, true);
                }
            };

            const updatePairCount = (count) => {
                count = Math.max(1, Math.min(MAX_PAIRS, Math.trunc(Number(count) || 1)));
                // Reconcile physical sockets by name, not just the cached count.
                // Undo/redo and onConfigure can restore/remove sockets independently
                // of _yanpPairCount; relying on the cache creates empty duplicates.
                for (let n = MAX_PAIRS; n > count; n--) {
                    const name = `text_${n}`;
                    const inputIndex = this.inputs?.findIndex(s => s.name === name) ?? -1;
                    const outputIndex = this.outputs?.findIndex(s => s.name === name) ?? -1;
                    if (inputIndex >= 0) this.removeInput(inputIndex);
                    if (outputIndex >= 0) this.removeOutput(outputIndex);
                }
                for (let n = 1; n <= count; n++) {
                    const name = n === 1 ? "text" : `text_${n}`;
                    if (!(this.inputs || []).some(s => s.name === name)) this.addInput(name, 'STRING');
                    if (!(this.outputs || []).some(s => s.name === name)) this.addOutput(name, 'STRING');
                }
                this._yanpPairCount = count;
                this.properties ??= {};
                this.properties.yanpLoraPairCount = count;
                fitMinimumHeight();
                app.graph?.setDirtyCanvas?.(true, true);
            };
            const pairIsConnected = (index) => {
                const name = index === 1 ? 'text' : `text_${index}`;
                const input = this.inputs?.find(slot => slot.name === name);
                const output = this.outputs?.find(slot => slot.name === name);
                return (input?.link != null) || !!output?.links?.length;
            };

            // Normalize sockets restored from older workflows. Keep any linked
            // socket, and discard extra *unlinked* copies of the same slot.
            // Do not remove linked sockets: doing so would destroy user cables.
            const cleanLegacySockets = () => {
                let changed = false;
                for (const side of ["input", "output"]) {
                    const sockets = () => side === "input" ? (this.inputs || []) : (this.outputs || []);
                    const linked = slot => side === "input"
                        ? slot.link != null : (slot.links?.length ?? 0) > 0;
                    const remove = index => side === "input"
                        ? this.removeInput(index) : this.removeOutput(index);

                    for (let n = 1; n <= MAX_PAIRS; n++) {
                        const name = n === 1 ? "text" : `text_${n}`;
                        const indices = sockets().map((slot, i) => slot.name === name ? i : -1)
                            .filter(i => i >= 0);
                        if (indices.length <= 1) continue;
                        // Prefer the connected occurrence if one exists.
                        const retained = indices.find(i => linked(sockets()[i])) ?? indices[0];
                        for (const i of indices.slice().reverse()) {
                            if (i !== retained && !linked(sockets()[i])) {
                                remove(i);
                                changed = true;
                            }
                        }
                    }
                }
                return changed;
            };

            const refreshPairs = () => {
                if (this._yanpRestoringPairs) return;
                cleanLegacySockets();
                let highest = 0;
                for (let i = 1; i <= MAX_PAIRS; i++) {
                    if (pairIsConnected(i)) highest = i;
                }
                // Removes unused pre-existing trailing pairs as well as new ones.
                updatePairCount(Math.min(MAX_PAIRS, highest + 1));
            };

            this._yanpSchedulePairRefresh = () => {
                if (this._yanpRestoringPairs || this._yanpPairsUpdateScheduled) return;
                this._yanpPairsUpdateScheduled = true;
                // Wait for link restoration to complete before pruning sockets.
                requestAnimationFrame(() => requestAnimationFrame(() => {
                    this._yanpPairsUpdateScheduled = false;
                    refreshPairs();
                }));
            };
            this._yanpSetPairCount = updatePairCount;
            this._yanpGetPairCount = () => this._yanpPairCount;

            const roundStrength = (value) => {
                const number = Number(value ?? 1.0);
                return Number.isFinite(number) ? parseFloat(number.toFixed(2)) : 1.0;
            };

            const getState = () =>
                this._yanpLoraRows.map(row => ({
                    enabled: !!row.Enable.value,
                    name: row.Lora.value || "",
                    strength_model: roundStrength(row.ModelStrength.value),
                    strength_clip: roundStrength(row.ClipStrength.value),
                    position: row.Position.value,
                }));

            const writeState = () => {
                const state = getState();
                const serialized = JSON.stringify(state);

                if (this._yanpLoraDataWidget) {
                    this._yanpLoraDataWidget.value = serialized;
                }

                this.properties ??= {};
                this.properties.yanpLoraRows = state;
            };

            const sync = () => {
                writeState();
                this.setDirtyCanvas?.(true, true);
                app.graph?.setDirtyCanvas?.(true, true);
            };

            const renumberRows = () => {
                this._yanpLoraRows.forEach((row, index) => {
                    const number = index + 1;
                    for (const [key, title] of [
                        ["Enable", `Enable ${number}`],
                        ["Lora", `LoRA ${number}`],
                        ["ModelStrength", `Model Strength ${number}`],
                        ["ClipStrength", `CLIP Strength ${number}`],
                        ["Position", `Position ${number}`],
                        ["Remove", `− Remove ${number}`],
                    ]) {
                        // The name is a permanent, unique widget key. Changing it
                        // or reusing one triggers '#1' on Vue widget registration.
                        // Only the user-facing label gets renumbered.
                        row[key].label = title;
                    }
                });
                this.widgets = [...(this.widgets || [])];
                this.setDirtyCanvas?.(true, true);
                app.graph?.setDirtyCanvas?.(true, true);
            };

            const removeRow = (row) => {
                const doomed = new Set([
                    row.Enable,
                    row.Lora,
                    row.ModelStrength,
                    row.ClipStrength,
                    row.Position,
                    row.Remove,
                ]);

                this.widgets = (this.widgets || []).filter(widget => !doomed.has(widget));
                this._yanpLoraRows = this._yanpLoraRows.filter(candidate => candidate !== row);

                renumberRows();
                sync();

                requestAnimationFrame(() => {
                    this.setDirtyCanvas?.(true, true);
                    app.graph?.setDirtyCanvas?.(true, true);
                });
            };

            const addRow = (saved = null, doSync = true) => {
                const index = this._yanpLoraRows.length + 1;
                const row = {};
                // Never recycle widget identifiers, even after removing a row.
                const serial = ++this._yanpLoraSerial;
                const widgetKey = (kind) => `yanpLora_${serial}_${kind}`;

                row.Enable = this.addWidget(
                    "toggle",
                    widgetKey("Enable"),
                    saved?.enabled ?? true,
                    () => sync(),
                    {
                        on: "On",
                        off: "Off",
                    }
                );

                row.Lora = this.addWidget(
                    "combo",
                    widgetKey("Lora"),
                    saved?.name ?? "",
                    () => sync(),
                    { values: () => [...new Set([...(this._yanpLoraNames || []), row.Lora?.value].filter(Boolean))] }
                );

                const addStrength = (kind, initial) => this.addWidget(
                    "number", widgetKey(kind), roundStrength(initial ?? 1.0), () => sync(),
                    { min: -10, max: 10, step: 0.1, step2: 0.05, precision: 2 }
                );
                row.ModelStrength = addStrength("ModelStrength", saved?.strength_model);
                row.ClipStrength = addStrength("ClipStrength", saved?.strength_clip);

                row.Position = this.addWidget(
                    "combo",
                    widgetKey("Position"),
                    saved?.position === "After" ? "After" : "Before",
                    () => sync(),
                    { values: ["Before", "After"] }
                );

                row.Remove = this.addWidget(
                    "button",
                    widgetKey("Remove"),
                    null,
                    () => removeRow(row)
                );

                // Row controls are frontend-only. Their persistent state is
                // serialized through loraData / yanpLoraRows,
                // never as independent backend input fields.
                for (const widget of Object.values(row)) {
                    widget.options ??= {};
                    widget.options.serialize = false;
                }

                this._yanpLoraRows.push(row);
                renumberRows();

                if (doSync) sync();
                app.graph?.setDirtyCanvas?.(true, true);
            };

            const clearRows = () => {
                const doomed = new Set();
                for (const row of this._yanpLoraRows) {
                    doomed.add(row.Enable);
                    doomed.add(row.Lora);
                    doomed.add(row.ModelStrength);
                    doomed.add(row.ClipStrength);
                    doomed.add(row.Position);
                    doomed.add(row.Remove);
                }
                this.widgets = (this.widgets || []).filter(widget => !doomed.has(widget));
                this._yanpLoraRows = [];
            };

            const restoreState = (state) => {
                if (!Array.isArray(state)) return;

                clearRows();
                state.forEach(row => addRow(row, false));
                sync();
            };

            this._yanpRestoreLoraState = restoreState;
            this._yanpGetLoraState = getState;
            this._yanpSyncLoraState = writeState;

            // Loras have their own position selector in each row.
            const addLoraButton = this.addWidget("button", "+ Add LoRA", null, () => addRow());
            // A button is not an API input. Without this flag some ComfyUI
            // frontends send "+ Add LoRA" to the Python validator.
            addLoraButton.options ??= {};
            addLoraButton.options.serialize = false;

            api.fetchApi("/yanp/lora_loader/loras")
                .then(response => response.json())
                .then(names => {
                    this._yanpLoraNames = Array.isArray(names) ? names : [];
                    this.setDirtyCanvas?.(true, true);
                })
                .catch(() => {
                    this._yanpLoraNames = [];
                });

            // The native initial height can reflect all eight backend output slots.
            requestAnimationFrame(() => {
                // Do not overwrite a size restored by onConfigure in the meantime.
                if (!this._yanpLoraConfigured) fitMinimumHeight(true);
            });
            return result;
        };

        nodeType.prototype.onConnectionsChange = function () {
            const result = onConnectionsChange?.apply(this, arguments);
            this._yanpSchedulePairRefresh?.();
            return result;
        };

        nodeType.prototype.onConfigure = function (info) {
            // Capture the saved state BEFORE the original configure logic:
            // widget callbacks invoked during loading can overwrite properties.
            const savedState = info?.properties?.yanpLoraRows;
            const snapshot = Array.isArray(savedState)
                ? savedState.map(row => ({ ...row }))
                : null;

            const savedPairs = Math.max(1, Math.min(MAX_PAIRS,
                Number(info?.properties?.yanpLoraPairCount || 1)));
            // Migrate old polymorphic socket names/types, retaining the row
            // configuration. Old MODEL/CLIP cables must be rewired as text.
            for (const side of ["inputs", "outputs"]) {
                for (const [index, slot] of (info?.[side] || []).entries()) {
                    if (/^io_[1-8]$/.test(slot.name || "") || slot.type === "*") {
                        const name = index === 0 ? "text" : `text_${index + 1}`;
                        slot.name = name;
                        slot.type = "STRING";
                        delete slot.label;
                        delete slot._yanpPortId;
                    }
                }
            }
            // Restore before LiteGraph reinstates links to dynamic slots.
            this._yanpRestoringPairs = true;
            this._yanpSetPairCount?.(savedPairs);
            const result = onConfigure?.apply(this, arguments);
            this._yanpLoraConfigured = true;
            // Older workflows may have the dynamic slots but no property.
            const inferredPairs = Math.max(
                1,
                savedPairs,
                ...(info?.inputs || []).filter(s => s.link != null).map(s =>
                    s.name === 'text' ? 1 : (Number(/^text_(\d+)$/.exec(s.name)?.[1]) || 0)
                ),
                ...(info?.outputs || []).filter(s => s.links?.length).map(s =>
                    s.name === 'text' ? 1 : (Number(/^text_(\d+)$/.exec(s.name)?.[1]) || 0)
                )
            );
            this._yanpSetPairCount?.(inferredPairs);
            this._yanpRestoringPairs = false;
            // Links can be restored after onConfigure, so reconcile next tick.
            this._yanpSchedulePairRefresh?.();

            // Restore synchronously. A deferred animation frame could apply an
            // old snapshot after the user has already changed the node.
            if (snapshot) {
                this._yanpRestoreLoraState?.(snapshot);
            }

            return result;
        };

        nodeType.prototype.onSerialize = function (data) {
            this._yanpSyncLoraState?.();
            const result = onSerialize?.apply(this, arguments);

            data.properties ??= {};
            data.properties.yanpLoraRows = this._yanpGetLoraState?.() ?? [];
            data.properties.yanpLoraPairCount = this._yanpGetPairCount?.() ?? 1;

            return result;
        };
    },
});
