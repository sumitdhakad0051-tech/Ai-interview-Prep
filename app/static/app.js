let resumeText = "";

async function uploadResume() {
  const fileInput = document.getElementById("resumeFile");
  if (!fileInput.files.length) return alert("Choose a resume file first.");

  const formData = new FormData();
  formData.append("resume", fileInput.files[0]);

  const res = await fetch("/api/upload-resume", { method: "POST", body: formData });
  const data = await res.json();

  if (data.sections) {
    resumeText = data.sections._raw_text || "";
  }
  document.getElementById("resumeOutput").textContent = JSON.stringify(data, null, 2);
}

async function runMatch() {
  const jdText = document.getElementById("jdText").value;
  if (!resumeText || !jdText) return alert("Upload a resume and paste a job description first.");

  const res = await fetch("/api/match", {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({ resume_text: resumeText, job_description: jdText }),
  });
  const data = await res.json();
  window.lastMatch = data;
  document.getElementById("matchOutput").textContent = JSON.stringify(data, null, 2);
}

async function getQuestions() {
  if (!window.lastMatch) return alert("Run the match analysis first.");

  const res = await fetch("/api/questions", {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({
      matched_skills: window.lastMatch.matched_skills,
      missing_skills: window.lastMatch.missing_skills,
    }),
  });
  const data = await res.json();
  document.getElementById("questionsOutput").textContent = JSON.stringify(data, null, 2);
}
