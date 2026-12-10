"use strict";

/* =========================================
   JOBCAT — QUICK CAPTURE
   Opens the "Save a job" dialog from any page.
   ========================================= */

document.addEventListener("DOMContentLoaded", () => {

    const dialog = document.getElementById("capture-dialog");
    const trigger = document.getElementById("capture-toggle");
    const form = document.getElementById("capture-form");
    const closeButton = document.getElementById("capture-close");
    const cancelButton = document.getElementById("capture-cancel");
    const firstField = document.getElementById("capture-job-title");

    if (!dialog || !trigger || !form) {
        return;
    }

    // Without native dialogs the button stays hidden; jobs can
    // still be added from the command line.
    if (typeof dialog.showModal !== "function") {
        return;
    }

    trigger.hidden = false;

    let previousFocus = null;

    function openCapture() {

        if (dialog.open) return;

        previousFocus = document.activeElement;

        dialog.showModal();

        firstField?.focus();

    }

    function closeCapture() {

        if (dialog.open) {
            dialog.close();
        }

    }

    trigger.addEventListener("click", openCapture);

    closeButton?.addEventListener("click", closeCapture);

    cancelButton?.addEventListener("click", () => {
        form.reset();
        closeCapture();
    });

    // A click on the backdrop lands on the dialog element itself.
    dialog.addEventListener("click", (event) => {
        if (event.target === dialog) {
            closeCapture();
        }
    });

    dialog.addEventListener("close", () => {
        if (previousFocus && typeof previousFocus.focus === "function") {
            previousFocus.focus();
        }
    });

});
