document.getElementById("projectForm").addEventListener("submit", async (e) => {
  e.preventDefault();

  const data = {
    name: document.getElementById("name").value,
    email: document.getElementById("email").value,
    project_title: document.getElementById("project_title").value,
    description: document.getElementById("description").value,
    experience_level: document.getElementById("experience_level").value,
  };

  try {
    // در Request.js خط ۱۰ رو عوض کنید:
    const response = await fetch("http://localhost:8000/request-project", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify(data),
    });

    const result = await response.json();

    if (result.status === "success") {
      document.getElementById("responseMessage").style.color = "#1b5e20";
      document.getElementById("responseMessage").textContent =
        "درخواست با موفقیت ارسال شد!";
      document.getElementById("projectForm").reset();
    } else {
      document.getElementById("responseMessage").style.color = "#d50000";
      document.getElementById("responseMessage").textContent =
        "خطا در ارسال درخواست!";
    }
  } catch (error) {
    console.error("Error:", error);
    document.getElementById("responseMessage").style.color = "#d50000";
    document.getElementById("responseMessage").textContent =
      "ارتباط با سرور برقرار نشد.";
  }
});
