
"use strict";

document.addEventListener("DOMContentLoaded", () => {

    const MIN_SELECTIONS = 2;
    const MAX_SELECTIONS = 4;


    // =====================================
    // OPPORTUNITY SELECTION
    // =====================================

    const form = document.getElementById(
        "comparison-form"
    );

    if (form) {

        const checkboxes = Array.from(
            form.querySelectorAll(
                'input[name="job_id"]'
            )
        );

        const counter = document.getElementById(
            "comparison-selection-count"
        );

        const submit = document.getElementById(
            "comparison-submit"
        );

        const error = document.getElementById(
            "comparison-selection-error"
        );


        function selectedCount() {

            return checkboxes.filter(
                checkbox => checkbox.checked
            ).length;

        }


        function updateSelection() {

            const count = selectedCount();

            if (counter) {

                counter.textContent =
                    `${count} of ${MAX_SELECTIONS} selected`;

            }

            checkboxes.forEach(checkbox => {

                checkbox.disabled =
                    count >= MAX_SELECTIONS
                    && !checkbox.checked;

            });

            if (submit) {

                submit.disabled =
                    count < MIN_SELECTIONS
                    || count > MAX_SELECTIONS;

            }

            if (error) {

                error.hidden = true;
                error.textContent = "";

            }

        }


        checkboxes.forEach(checkbox => {

            checkbox.addEventListener(
                "change",
                updateSelection
            );

        });


        form.addEventListener("submit", event => {

            const count = selectedCount();

            if (
                count < MIN_SELECTIONS
                || count > MAX_SELECTIONS
            ) {

                event.preventDefault();

                if (error) {

                    error.textContent =
                        "Select between two and four opportunities.";

                    error.hidden = false;

                }

            }

        });

        updateSelection();

    }


    // =====================================
    // DIFFERENCES-ONLY VIEW
    // =====================================

    const differenceToggle =
        document.getElementById(
            "comparison-differences"
        );

    const tableGroups = Array.from(
        document.querySelectorAll(
            ".comparison-table-group"
        )
    );

    const noDifferences =
        document.getElementById(
            "comparison-no-differences"
        );


    function rowHasDifference(row) {

        const cells = Array.from(
            row.querySelectorAll(
                "[data-comparison-value]"
            )
        );

        const values = cells.map(cell => {

            return (
                cell.dataset.comparisonValue || ""
            )
                .trim()
                .toLowerCase();

        });

        return new Set(values).size > 1;

    }


    function updateDifferences() {

        if (!differenceToggle) {
            return;
        }

        const differencesOnly =
            differenceToggle.checked;

        let visibleRows = 0;

        tableGroups.forEach(group => {

            const rows = Array.from(
                group.querySelectorAll(
                    ".comparison-data-row"
                )
            );

            let groupVisibleRows = 0;

            rows.forEach(row => {

                const visible =
                    !differencesOnly
                    || rowHasDifference(row);

                row.hidden = !visible;

                if (visible) {

                    groupVisibleRows += 1;
                    visibleRows += 1;

                }

            });

            group.hidden =
                groupVisibleRows === 0;

        });

        if (noDifferences) {

            noDifferences.hidden =
                visibleRows !== 0;

        }

    }


    if (differenceToggle) {

        differenceToggle.addEventListener(
            "change",
            updateDifferences
        );

        updateDifferences();

    }


    // =====================================
    // COPY EMPLOYER QUESTIONS
    // =====================================

    const copyButton =
        document.getElementById(
            "comparison-copy-questions"
        );

    const questionList =
        document.getElementById(
            "comparison-question-list"
        );

    const copyStatus =
        document.getElementById(
            "comparison-copy-status"
        );


    if (
        copyButton
        && questionList
        && navigator.clipboard
        && window.isSecureContext
    ) {

        copyButton.hidden = false;

        copyButton.addEventListener(
            "click",
            async () => {

                const questions = Array.from(
                    questionList.querySelectorAll(
                        ".comparison-question"
                    )
                );

                const content = questions.map(
                    (question, index) => {

                        const text =
                            question.querySelector(
                                ".comparison-question-text"
                            );

                        const tags = Array.from(
                            question.querySelectorAll(
                                ".comparison-question-tag"
                            )
                        ).map(
                            tag => tag.textContent.trim()
                        );

                        return [
                            `${index + 1}. ${
                                text
                                    ? text.textContent.trim()
                                    : ""
                            }`,
                            `Relevant to: ${tags.join("; ")}`
                        ].join("\n");

                    }
                ).join("\n\n");

                try {

                    await navigator.clipboard.writeText(
                        content
                    );

                    if (copyStatus) {

                        copyStatus.textContent =
                            "Questions copied to clipboard.";

                    }

                } catch {

                    if (copyStatus) {

                        copyStatus.textContent =
                            "Clipboard access unavailable. "
                            + "Select and copy the questions manually.";

                    }

                }

            }
        );

    }

});
