import { app } from "../../scripts/app.js";
import { api } from "../../scripts/api.js";

app.registerExtension({
    name: "yanp.quick_gallery",

    nodeCreated(node) {
        if (node.comfyClass !== "YANPQuickGallery") return;
        const directory = node.widgets.find(widget => widget.name === "directory");
        const panel = document.createElement("div");
        panel.style.cssText = "display:flex;flex-direction:column;gap:6px;height:100%";
        const image = document.createElement("img");
        image.style.cssText = "width:100%;flex:1;min-height:0;object-fit:contain";
        const controls = document.createElement("div");
        controls.style.cssText = "display:flex;justify-content:center;gap:6px";
        const status = document.createElement("div");
        status.style.cssText = "text-align:center;overflow:hidden;text-overflow:ellipsis;white-space:nowrap";
        status.setAttribute("aria-live", "polite");
        panel.append(image, controls, status);

        let images = [];
        let index = 0;
        let folder = "";
        let loadedDirectory;
        let message = "Loading…";
        let pending = false;
        let removed = false;

        const buttons = [
            ["⏮", "First", () => 0],
            ["◀", "Previous", () => index - 1],
            ["▶", "Next", () => index + 1],
            ["⏭", "Last", () => images.length - 1],
        ].map(([label, title, next]) => {
            const button = document.createElement("button");
            button.type = "button";
            button.textContent = label;
            button.title = title;
            button.setAttribute("aria-label", title);
            button.addEventListener("click", () => {
                index = next();
                render();
            });
            controls.append(button);
            return button;
        });

        image.addEventListener("wheel", event => {
            if (event.ctrlKey || !event.deltaY || !images.length) return;
            event.preventDefault();
            event.stopPropagation();
            index = Math.max(0, Math.min(images.length - 1, index + Math.sign(event.deltaY)));
            render();
        }, { passive: false });

        function render() {
            const current = images[index];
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
            buttons[0].disabled = buttons[1].disabled = !current || index === 0;
            buttons[2].disabled = buttons[3].disabled = !current || index === images.length - 1;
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

                const selected = loadedDirectory === requested ? images[index]?.name : undefined;
                const last = index === images.length - 1;
                loadedDirectory = requested;
                folder = data.folder;
                images = data.images;
                const previous = images.findIndex(item => item.name === selected);
                index = Math.max(0, last || previous < 0 ? images.length - 1 : previous);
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

        const widget = node.addDOMWidget("gallery", "quick-gallery", panel, { serialize: false });
        widget.computeSize = () => [300, 240];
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
