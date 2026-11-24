<dialog
    id="command-palette"
    class="command-palette"
    aria-labelledby="command-title"
    data-home="{{ url_for('home') }}"
    data-jobs="{{ url_for('jobs') }}"
    data-board="{{ url_for('board') }}"
    data-profile="{{ url_for('profile') }}"
    data-privacy="{{ url_for('data') }}"
>
    <div class="command-header">

        <svg width="22" height="22"
             viewBox="0 0 24 24"
             fill="none"
             stroke="currentColor"
             stroke-width="1.7"
             aria-hidden="true">
            <circle cx="10.5" cy="10.5" r="6.5"/>
            <path d="m16 16 5 5"/>
        </svg>

        <label id="command-title"
               for="command-input"
               class="sr-only">
            Search pages and actions
        </label>

        <input
            id="command-input"
            type="search"
            placeholder="Search pages and actions..."
            autocomplete="off"
            spellcheck="false"
        >

        <button
            id="command-close"
            type="button"
            class="command-close"
            aria-label="Close search"
        >
            Esc
        </button>

    </div>

    <div
        id="command-results"
        class="command-results"
        aria-label="Available commands"
    ></div>

    <p
        id="command-status"
        class="sr-only"
        aria-live="polite"
    ></p>

    <div class="command-footer">
        <span><kbd>↑</kbd> <kbd>↓</kbd> Navigate</span>
        <span><kbd>↵</kbd> Select</span>
        <span><kbd>Esc</kbd> Close</span>
    </div>

</dialog>
"use strict";

/* =========================================
   JOBCAT — PERSONAL WORKSPACE ENGINE
   Focus Mode and Energy Mode
   ========================================= */

document.addEventListener("DOMContentLoaded", () => {

    const storage = {

        get(key, fallback) {
            try {
                return localStorage.getItem(key) ?? fallback;
            } catch {
                return fallback;
            }
        },

        set(key, value) {
            try {
                localStorage.setItem(key, value);
            } catch {
                // Preferences remain usable for this session.
            }
        }

    };

    /* 01 — Focus Mode */

    const focusButton = document.getElementById("focus-toggle");
    const focusLabel = document.getElementById("focus-label");

    let focusEnabled =
        storage.get("jobcat.focus", "false") === "true";

    function applyFocusMode() {

        document.body.classList.toggle(
            "focus-mode",
            focusEnabled
        );

        if (focusButton) {
            focusButton.setAttribute(
                "aria-pressed",
                String(focusEnabled)
            );
        }

        if (focusLabel) {
            focusLabel.textContent = focusEnabled
                ? "Exit Focus Mode"
                : "Focus Mode";
        }

    }

    if (focusButton) {

        focusButton.hidden = false;

        applyFocusMode();

        focusButton.addEventListener("click", () => {

            focusEnabled = !focusEnabled;

            storage.set(
                "jobcat.focus",
                String(focusEnabled)
            );

            applyFocusMode();

        });

    }

    document.addEventListener("keydown", event => {

        if (
            event.key === "Escape" &&
            focusEnabled &&
            !event.defaultPrevented
        ) {

            focusEnabled = false;

            storage.set("jobcat.focus", "false");

            applyFocusMode();

        }

    });


    /* 02 — Energy Mode */

    const energyPanel =
        document.getElementById("energy-panel");

    const recommendations =
        document.getElementById("energy-recommendations");

    if (!energyPanel || !recommendations) {
        return;
    }

    const energyLevels = {
        low: 0,
        balanced: 1,
        high: 2
    };

    const allowedTimes = [5, 15, 30, 60];

    let selectedEnergy =
        storage.get("jobcat.energy", "low");

    let selectedTime =
        Number(storage.get("jobcat.time", "15"));

    if (!Object.hasOwn(energyLevels, selectedEnergy)) {
        selectedEnergy = "low";
    }

    if (!allowedTimes.includes(selectedTime)) {
        selectedTime = 15;
    }


    /* 03 — Activity library */

    const activities = [

        {
            title: "Review one saved job",
            description: "Look at one opportunity.",
            minutes: 5,
            energy: 0,
            url: recommendations.dataset.jobsUrl
        },

        {
            title: "Update your application board",
            description: "Organize your current applications.",
            minutes: 5,
            energy: 0,
            url: recommendations.dataset.boardUrl
        },

        {
            title: "Review your career profile",
            description: "Check one section of your experience.",
            minutes: 10,
            energy: 0,
            url: recommendations.dataset.profileUrl
        },

        {
            title: "Research a potential employer",
            description: "Choose one company to learn about.",
            minutes: 15,
            energy: 1,
            url: recommendations.dataset.jobsUrl
        },

        {
            title: "Review application requirements",
            description: "Identify the qualifications that matter.",
            minutes: 20,
            energy: 1,
            url: recommendations.dataset.jobsUrl
        },

        {
            title: "Prepare a tailored application",
            description: "Work on an application draft.",
            minutes: 30,
            energy: 2,
            url: recommendations.dataset.jobsUrl
        },

        {
            title: "Review and update your resume",
            description: "Improve your professional profile.",
            minutes: 45,
            energy: 2,
            url: recommendations.dataset.profileUrl
        }

    ];


    /* 04 — Recommendation engine */

    function renderRecommendations() {

        recommendations.replaceChildren();

        const maximumEnergy =
            energyLevels[selectedEnergy];

        const availableActivities = activities

            .filter(activity =>
                activity.minutes <= selectedTime &&
                activity.energy <= maximumEnergy
            )

            .sort((a, b) =>
                b.energy - a.energy ||
                a.minutes - b.minutes
            )

            .slice(0, 3);

        if (availableActivities.length === 0) {

            const message = document.createElement("p");

            message.className = "muted";
            message.textContent =
                "Nothing needs your attention right now.";

            recommendations.appendChild(message);

            return;

        }

        availableActivities.forEach(activity => {

            const item = document.createElement("a");
            item.className = "energy-task";
            item.href = activity.url;

            const content = document.createElement("div");
            content.className = "energy-task-content";

            const title = document.createElement("strong");
            title.textContent = activity.title;

            const description = document.createElement("small");
            description.textContent = activity.description;

            const duration = document.createElement("span");
            duration.className = "task-duration";
            duration.textContent = `${activity.minutes} min`;

            const arrow = document.createElement("span");
            arrow.className = "task-arrow";
            arrow.textContent = "→";
            arrow.setAttribute("aria-hidden", "true");

            content.append(title, description);

            item.append(content, duration, arrow);

            recommendations.appendChild(item);

        });

    }


    /* 05 — Energy controls */

    document.querySelectorAll('input[name="energy"]')
        .forEach(input => {

            input.checked = input.value === selectedEnergy;

            input.addEventListener("change", () => {

                selectedEnergy = input.value;

                storage.set("jobcat.energy", selectedEnergy);

                renderRecommendations();

            });

        });

    document.querySelectorAll('input[name="available-time"]')
        .forEach(input => {

            input.checked =
                Number(input.value) === selectedTime;

            input.addEventListener("change", () => {

                selectedTime = Number(input.value);

                storage.set(
                    "jobcat.time",
                    String(selectedTime)
                );

                renderRecommendations();

            });

        });

    renderRecommendations();

    energyPanel.hidden = false;

});
