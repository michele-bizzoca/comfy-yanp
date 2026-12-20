import { app } from "../../scripts/app.js";
import { api } from "../../scripts/api.js";

app.registerExtension({
    name: "yanp.quick_gallery",

    nodeCreated(node) {
        if (node.comfyClass !== "YANPQuickGallery") return;
        const directory = node.widgets.find(widget => widget.name === "directory");
        directory.label = "subfolder";
        const selection = node.widgets.find(widget => widget.name === "selected_image");
        selection.type = "hidden";
        selection.computeSize = () => [0, -4];
        const padding = 6;
        function addSpacer(name, index) {
            const spacer = node.addCustomWidget({
                name, type: "quick-gallery-spacer", options: { serialize: false },
                computeSize: () => [0, padding], draw() {},
            });
            node.widgets.splice(node.widgets.indexOf(spacer), 1);
            node.widgets.splice(index, 0, spacer);
        }

        const directoryIndex = node.widgets.indexOf(directory);
        addSpacer("directory-top-space", directoryIndex);

        const panel = document.createElement("div");
        panel.style.cssText = "display:flex;flex-direction:column;height:100%;box-sizing:border-box";
        panel.style.gap = (padding + 4) + "px";
        panel.style.paddingBottom = padding + "px";
        const image = document.createElement("img");
        image.style.cssText = "width:100%;flex:1 1 0;min-height:0;object-fit:contain";
        const status = document.createElement("div");
        status.style.cssText = "flex-shrink:0;text-align:center;overflow:hidden;text-overflow:ellipsis;white-space:nowrap";
        status.style.fontSize = "80%";
        status.setAttribute("aria-live", "polite");
        panel.append(image, status);

        let images = [];
        let index = 0;
        let folder = "";
        let loadedDirectory;
        let restoredSelection = selection.value;
        let message = "Loading…";
        let pending = false;
        let removed = false;

        image.addEventListener("wheel", event => {
            if (event.ctrlKey || !event.deltaY || !images.length) return;
            event.preventDefault();
            event.stopPropagation();
            index = Math.max(0, Math.min(images.length - 1, index + Math.sign(event.deltaY)));
            render();
        }, { passive: false });

        function render() {
            const current = images[index];
            selection.value = current?.name ?? restoredSelection ?? "";
            image.hidden = !current;
            if (current) {
                const query = new URLSearchParams({
                    type: "output", subfolder: folder === "." ? "" : folder,
                    filename: current.name, v: current.modified,
                });
                const source = api.apiURL("/view?" + query);
                if (image.getAttribute("src") !== source) image.src = source;
                image.alt = current.name;
            } else {
                image.removeAttribute("src");
            }
            status.textContent = current
                ? (index + 1) + " / " + images.length + " · " + current.name
                : message;
            status.title = status.textContent;
        }

        async function refresh() {
            if (pending || removed || !panel.isConnected) return;
            pending = true;
            const requested = String(directory.value ?? "");
            try {
                const query = new URLSearchParams({ directory: requested });
                const response = await api.fetchApi("/yanp/quick-gallery?" + query, {
                    cache: "no-store",
                });
                if (!response.ok) throw new Error(await response.text());
                const data = await response.json();
                if (removed || requested !== String(directory.value ?? "")) return;

                const selected = loadedDirectory === requested ? images[index]?.name : restoredSelection;
                restoredSelection = undefined;
                const followNewest = loadedDirectory === requested && index === 0;
                loadedDirectory = requested;
                folder = data.folder;
                images = [...data.images].reverse();
                const previous = images.findIndex(item => item.name === selected);
                index = followNewest ? 0 : Math.max(0, previous);
                message = "No images in this folder";
                render();
            } catch (error) {
                if (removed || requested !== String(directory.value ?? "")) return;
                images = [];
                index = 0;
                message = error.message || "Could not read the folder";
                render();
            } finally {
                pending = false;
            }
        }

        node.addDOMWidget("gallery", "quick-gallery", panel, {
            serialize: false,
            getHeight: () => "100%",
            getMinHeight: () => 80,
        });
        node.setSize([320, 340]);
        render();
        const timer = setInterval(refresh, 1500);
        const onRemoved = node.onRemoved;
        node.onRemoved = function (...args) {
            removed = true;
            clearInterval(timer);
            return onRemoved?.apply(this, args);
        };
    },
});
