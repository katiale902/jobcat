
"use strict";

/* =========================================
   JOBCAT — COMMAND PALETTE
   ========================================= */

document.addEventListener("DOMContentLoaded", () => {

    const palette = document.getElementById("command-palette");
    const trigger = document.getElementById("command-toggle");
    const input = document.getElementById("command-input");
    const results = document.getElementById("command-results");
    const closeButton = document.getElementById("command-close");
    const status = document.getElementById("command-status");
    const shortcut = document.getElementById("command-shortcut");

    if (!palette || !trigger || !input || !results) {
        return;
    }

    if (typeof palette.showModal !== "function") {
        return;
    }

    trigger.hidden = false;

    const isMac = /Mac|iPhone|iPad/.test(
        navigator.platform || ""
    );

    if (shortcut) {
        shortcut.textContent = isMac ? "⌘ K" : "Ctrl K";
    }

    let selectedIndex = 0;
    let filteredCommands = [];
    let previousFocus = null;

    /* 01 — Available commands */

    const commands = [
       
{
    title: "Career Discovery",
    description: "Explore alternative professional pathways",
    keywords: "career transition discovery skills profession development future",
    icon: "✳",
    group: "Navigation",
    action: () => navigate(palette.dataset.discovery)
},

       
{
    title: "Compare opportunities",
    description: "Compare saved jobs side by side",
    keywords: "compare salary decision benefits shortlist opportunities",
    icon: "◫",
    group: "Navigation",
    action: () => navigate(palette.dataset.comparison)
},

       
{
    title: "Job Detective",
    description: "Investigate saved job opportunities",
    keywords: "investigate scam warnings employer salary benefits detective",
    icon: "⊙",
    group: "Navigation",
    action: () => navigate(palette.dataset.detective)
},

{
    title: "Career DNA",
    description: "Discover your professional capabilities",
    keywords: "skills talent experience strengths career intelligence",
    icon: "◈",
    group: "Navigation",
    action: () => navigate(palette.dataset.careerDna)
},
        {
            title: "Today",
            description: "Open your personal workspace",
            keywords: "home dashboard reminders priorities",
            icon: "⌂",
            group: "Navigation",
            action: () => navigate(palette.dataset.home)
        },

        {
            title: "Opportunities",
            description: "Explore saved jobs",
            keywords: "jobs search find work employers",
            icon: "⌕",
            group: "Navigation",
            action: () => navigate(palette.dataset.jobs)
        },

        {
            title: "Applications",
            description: "Open your application board",
            keywords: "board tracker interviews status",
            icon: "▤",
            group: "Navigation",
            action: () => navigate(palette.dataset.board)
        },

        {
            title: "Career profile",
            description: "Manage your professional experience",
            keywords: "resume skills education experience cv",
            icon: "◎",
            group: "Navigation",
            action: () => navigate(palette.dataset.profile)
        },

        {
            title: "Privacy & data",
            description: "Manage your personal information",
            keywords: "settings export delete privacy",
            icon: "◇",
            group: "Navigation",
            action: () => navigate(palette.dataset.privacy)
        },

        {
            title: "Toggle Focus Mode",
            description: "Reduce visual distractions",
            keywords: "focus concentration minimal attention",
            icon: "⊙",
            group: "Quick actions",
            action: () => {
                document.getElementById("focus-toggle")?.click();
            }
        },

        {
            title: "Switch appearance",
            description: "Change between light and dark",
            keywords: "theme dark light color appearance",
            icon: "◐",
            group: "Quick actions",
            action: () => {
                document.querySelector(
                    '.sidebar button[name="theme"]'
                )?.click();
            }
        }

    ];

    function navigate(url) {

        if (!url) return;

        const destination = new URL(url, window.location.origin);

        if (destination.origin === window.location.origin) {
            window.location.assign(destination.href);
        }

    }


    /* 02 — Search */

    function searchCommands(query) {

        const terms = query
            .toLowerCase()
            .trim()
            .split(/\s+/)
            .filter(Boolean);

        return commands.filter(command => {

            const searchable = [
                command.title,
                command.description,
                command.keywords,
                command.group
            ].join(" ").toLowerCase();

            return terms.every(term =>
                searchable.includes(term)
            );

        });

    }


    /* 03 — Render results */

    function renderCommands() {

        results.replaceChildren();

        filteredCommands = searchCommands(input.value);

        selectedIndex = 0;

        if (status) {
            status.textContent =
                `${filteredCommands.length} commands available`;
        }

        if (filteredCommands.length === 0) {

            const empty = document.createElement("p");

            empty.className = "command-empty";
            empty.textContent = "No matching commands.";

            results.appendChild(empty);

            return;

        }

        let currentGroup = "";

        filteredCommands.forEach((command, index) => {

            if (command.group !== currentGroup) {

                currentGroup = command.group;

                const heading = document.createElement("p");

                heading.className = "command-group";
                heading.textContent = currentGroup;

                results.appendChild(heading);

            }

            const button = document.createElement("button");

            button.type = "button";
            button.className = "command-item";
            button.dataset.index = String(index);

            const icon = document.createElement("span");

            icon.className = "command-icon";
            icon.textContent = command.icon;
            icon.setAttribute("aria-hidden", "true");

            const content = document.createElement("span");

            content.className = "command-content";

            const title = document.createElement("strong");
            title.textContent = command.title;

            const description = document.createElement("small");
            description.textContent = command.description;

            const enter = document.createElement("span");

            enter.className = "command-enter";
            enter.textContent = "↵";
            enter.setAttribute("aria-hidden", "true");

            content.append(title, description);

            button.append(icon, content, enter);

            button.addEventListener("click", () => {
                executeCommand(index);
            });

            button.addEventListener("mouseenter", () => {
                selectedIndex = index;
                updateSelection(false);
            });

            button.addEventListener("focus", () => {
                selectedIndex = index;
                updateSelection(false);
            });

            results.appendChild(button);

        });

        updateSelection(false);

    }


    /* 04 — Keyboard selection */

    function updateSelection(scroll = true) {

        results.querySelectorAll(".command-item")
            .forEach((item, index) => {

                item.classList.toggle(
                    "is-selected",
                    index === selectedIndex
                );

                if (index === selectedIndex && scroll) {

                    item.scrollIntoView({
                        block: "nearest"
                    });

                }

            });

        if (status && filteredCommands[selectedIndex]) {
            status.textContent =
                filteredCommands[selectedIndex].title +
                ", " + (selectedIndex + 1) +
                " of " + filteredCommands.length;
        }

    }

    function executeCommand(index) {

        const command = filteredCommands[index];

        if (!command) return;

        closePalette();

        command.action();

    }


    /* 05 — Open and close */

    function openPalette() {

        if (palette.open) return;

        previousFocus = document.activeElement;

        input.value = "";

        palette.showModal();

        renderCommands();

        input.focus();

    }

    function closePalette() {

        if (palette.open) {
            palette.close();
        }

    }

    palette.addEventListener("close", () => {

        if (previousFocus instanceof HTMLElement) {
            previousFocus.focus();
        }

    });

    trigger.addEventListener("click", openPalette);

    closeButton?.addEventListener("click", closePalette);

    input.addEventListener("input", renderCommands);

    palette.addEventListener("click", event => {

        if (event.target === palette) {

            const rect = palette.getBoundingClientRect();

            if (
                event.clientX < rect.left ||
                event.clientX > rect.right ||
                event.clientY < rect.top ||
                event.clientY > rect.bottom
            ) {
                closePalette();
            }

        }

    });


    /* 06 — Global shortcuts */

    document.addEventListener("keydown", event => {

        if (
            (event.ctrlKey || event.metaKey) &&
            event.key.toLowerCase() === "k"
        ) {

            event.preventDefault();

            if (palette.open) {
                closePalette();
            } else {
                openPalette();
            }

        }

    });

    palette.addEventListener("keydown", event => {

        if (event.key === "Escape") {

            event.preventDefault();
            event.stopPropagation();

            closePalette();

            return;

        }

        if (!filteredCommands.length) return;

        if (event.key === "ArrowDown") {

            event.preventDefault();

            selectedIndex =
                (selectedIndex + 1) % filteredCommands.length;

            updateSelection();

            results.querySelectorAll(".command-item")
                [selectedIndex]?.focus();

        }

        if (event.key === "ArrowUp") {

            event.preventDefault();

            selectedIndex =
                (selectedIndex - 1 + filteredCommands.length)
                % filteredCommands.length;

            updateSelection();

            results.querySelectorAll(".command-item")
                [selectedIndex]?.focus();

        }

        if (event.key === "Enter" && event.target === input) {

            event.preventDefault();

            executeCommand(selectedIndex);

        }

    });

});
