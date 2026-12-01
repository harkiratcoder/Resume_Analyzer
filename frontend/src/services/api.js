export async function fetchHealth() {
  const res = await fetch('/api/health');
  if (!res.ok) {
    throw new Error('Unable to reach backend health endpoint.');
  }
  return res.json();
}

export async function analyzeResume({
  file,
  resumeText,
  jdText,
  redactContacts,
  demoMode,
  demoIncludeJd,
}) {
  const formData = new FormData();
  if (file) {
    formData.append('file', file);
  }
  formData.append('resume_text', resumeText || '');
  formData.append('jd_text', jdText || '');
  formData.append('redact_contacts', String(Boolean(redactContacts)));
  formData.append('demo_mode', String(Boolean(demoMode)));
  formData.append('demo_include_jd', String(Boolean(demoIncludeJd)));

  const res = await fetch('/api/analyze', {
    method: 'POST',
    body: formData,
  });

  const payload = await res.json().catch(() => ({}));
  if (!res.ok) {
    throw new Error(payload.detail || 'Resume analysis failed. Please check your input and try again.');
  }
  return payload;
}

export async function exportPdfReport(report) {
  const res = await fetch('/api/export/pdf', {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify(report),
  });

  if (!res.ok) {
    throw new Error('Failed to generate PDF report.');
  }

  const blob = await res.blob();
  const url = URL.createObjectURL(blob);
  const link = document.createElement('a');
  link.href = url;
  link.download = 'resume_analysis_report.pdf';
  document.body.appendChild(link);
  link.click();
  link.remove();
  URL.revokeObjectURL(url);
}

export function exportJsonReport(report) {
  const blob = new Blob([JSON.stringify(report, null, 2)], {
    type: 'application/json',
  });
  const url = URL.createObjectURL(blob);
  const link = document.createElement('a');
  link.href = url;
  link.download = 'resume_analysis_report.json';
  document.body.appendChild(link);
  link.click();
  link.remove();
  URL.revokeObjectURL(url);
}
