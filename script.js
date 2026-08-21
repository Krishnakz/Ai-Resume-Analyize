
const resumeUpload = document.getElementById("resumeUpload");
const fileName = document.getElementById("fileName");
const jobDescription = document.getElementById("jobDescription");
const wordCount = document.getElementById("wordCount");

const analyzeBtn = document.getElementById("analyzeBtn");
const loading = document.getElementById("loading");
const results = document.getElementById("results");
const reanalyzeBtn = document.getElementById("reanalyzeBtn");

const atsScoreElement = document.getElementById("atsScore");
const matchScoreElement = document.getElementById("matchScore");
const skillsFoundElement = document.getElementById("skillsFound");

const atsCircle = document.getElementById("atsCircle");
const matchCircle = document.getElementById("matchCircle");

const matchingSkillsContainer =
    document.getElementById("matchingSkills");

const missingSkillsContainer =
    document.getElementById("missingSkills");

const suggestionsList =
    document.getElementById("suggestionsList");


// ===============================
// FILE UPLOAD
// ===============================

resumeUpload.addEventListener("change", function () {

    if (this.files.length > 0) {

        const file = this.files[0];

        fileName.textContent = "✓ " + file.name;

    }

});


// ===============================
// WORD COUNT
// ===============================

jobDescription.addEventListener("input", function () {

    const text = this.value.trim();

    if (!text) {

        wordCount.textContent = "0 words";

        return;

    }

    const words = text.split(/\s+/).length;

    wordCount.textContent = words + " words";

});


// ===============================
// FORMAT SKILL
// ===============================

function formatSkill(skill) {

    return skill
        .split(" ")
        .map(word =>
            word.charAt(0).toUpperCase() +
            word.slice(1)
        )
        .join(" ");

}


// ===============================
// CREATE SKILL TAG
// ===============================

function createSkillTag(skill, type) {

    const tag = document.createElement("span");

    tag.classList.add("skill", type);

    tag.textContent = formatSkill(skill);

    return tag;

}


// ===============================
// ANIMATE SCORE
// ===============================

function animateScore(element, circle, target) {

    let current = 0;

    const interval = setInterval(() => {

        if (current >= target) {

            clearInterval(interval);

            return;

        }

        current++;

        element.textContent = current + "%";

    }, 15);


    const offset =
        314 - (314 * target) / 100;

    setTimeout(() => {

        circle.style.strokeDashoffset = offset;

    }, 100);

}


// ===============================
// ANIMATE NUMBER
// ===============================

function animateNumber(element, target) {

    let current = 0;

    const interval = setInterval(() => {

        if (current >= target) {

            clearInterval(interval);

            return;

        }

        current++;

        element.textContent = current;

    }, 80);

}


// ===============================
// ANALYZE RESUME
// ===============================

analyzeBtn.addEventListener(
    "click",
    analyzeResume
);


async function analyzeResume() {

    // Check resume

    if (resumeUpload.files.length === 0) {

        alert("Please upload your resume first!");

        return;

    }


    // Check job description

    if (!jobDescription.value.trim()) {

        alert("Please enter the job description!");

        return;

    }


    // Create FormData

    const formData = new FormData();

    formData.append(
        "resume",
        resumeUpload.files[0]
    );

    formData.append(
        "jobDescription",
        jobDescription.value
    );


    // Show loading

    results.classList.add("hidden");

    loading.classList.remove("hidden");

    analyzeBtn.disabled = true;

    analyzeBtn.innerHTML =
        "<span>✦</span><span>Analyzing with AI...</span>";


    try {

        // ===========================
        // SEND DATA TO FLASK
        // ===========================

        const response = await fetch(
            "/analyze",
            {
                method: "POST",
                body: formData
            }
        );


        const data = await response.json();


        // Check for error

        if (!response.ok) {

            throw new Error(
                data.error ||
                "Something went wrong."
            );

        }


        // ===========================
        // HIDE LOADING
        // ===========================

        loading.classList.add("hidden");

        results.classList.remove("hidden");


        // ===========================
        // RESET SCORES
        // ===========================

        atsScoreElement.textContent = "0%";

        matchScoreElement.textContent = "0%";

        atsCircle.style.strokeDashoffset = 314;

        matchCircle.style.strokeDashoffset = 314;


        // ===========================
        // UPDATE SCORES
        // ===========================

        animateScore(
            atsScoreElement,
            atsCircle,
            data.ats_score
        );


        animateScore(
            matchScoreElement,
            matchCircle,
            data.job_match
        );


        // Skills found

        animateNumber(
            skillsFoundElement,
            data.skills_found.length
        );


        // ===========================
        // MATCHING SKILLS
        // ===========================

        matchingSkillsContainer.innerHTML = "";


        if (
            !data.matching_skills ||
            data.matching_skills.length === 0
        ) {

            matchingSkillsContainer.innerHTML =
                "<p>No matching skills found.</p>";

        } else {

            data.matching_skills.forEach(skill => {

                matchingSkillsContainer.appendChild(

                    createSkillTag(
                        skill,
                        "matching"
                    )

                );

            });

        }


        // ===========================
        // MISSING SKILLS
        // ===========================

        missingSkillsContainer.innerHTML = "";


        if (
            !data.missing_skills ||
            data.missing_skills.length === 0
        ) {

            missingSkillsContainer.innerHTML =
                "<p>Great! No major skills are missing.</p>";

        } else {

            data.missing_skills.forEach(skill => {

                missingSkillsContainer.appendChild(

                    createSkillTag(
                        skill,
                        "missing"
                    )

                );

            });

        }


        // ===========================
        // AI SUGGESTIONS
        // ===========================

        displaySuggestions(data.suggestions);


        // Scroll to result

        results.scrollIntoView({

            behavior: "smooth",
            block: "start"

        });


    } catch (error) {

        console.error(error);

        loading.classList.add("hidden");

        alert(
            "Analysis failed: " +
            error.message
        );

    } finally {

        analyzeBtn.disabled = false;

        analyzeBtn.innerHTML =
            `
            <span>✦</span>
            <span>Analyze Resume with AI</span>
            <span class="arrow">→</span>
            `;

    }

}


// ===============================
// DISPLAY SUGGESTIONS
// ===============================

function displaySuggestions(suggestions) {

    suggestionsList.innerHTML = "";


    if (!suggestions || suggestions.length === 0) {

        suggestionsList.innerHTML =
            "<p>No suggestions available.</p>";

        return;

    }


    suggestions.forEach(
        (suggestion, index) => {

            const item =
                document.createElement("div");

            item.classList.add(
                "suggestion"
            );

            item.innerHTML =
                "<strong>" +
                (index + 1) +
                ".</strong> " +
                suggestion;

            suggestionsList.appendChild(item);

        }
    );

}


// ===============================
// ANALYZE AGAIN
// ===============================

reanalyzeBtn.addEventListener(
    "click",
    function () {

        results.classList.add("hidden");

        document
            .querySelector(".analyzer-card")
            .scrollIntoView({

                behavior: "smooth"

            });

    }
);

