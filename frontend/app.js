const form = document.getElementById('patient-form');
const output = document.getElementById('output');

function serializePatient() {
  return {
    patient_id: document.getElementById('patient_id').value.trim(),
    genomic_data: document.getElementById('genomic_data').value.trim(),
    medical_history: document.getElementById('medical_history').value.trim(),
    text_input: document.getElementById('text_input').value.trim(),
    voice_input: document.getElementById('voice_input').value.trim(),
    iot_sensor_data: {
      heart_rate: Number(document.getElementById('heart_rate').value),
      blood_pressure_sys: Number(document.getElementById('blood_pressure_sys').value),
      blood_pressure_dia: Number(document.getElementById('blood_pressure_dia').value),
      oxygen_saturation: Number(document.getElementById('oxygen_saturation').value),
      temperature: Number(document.getElementById('temperature').value),
      respiration_rate: Number(document.getElementById('respiration_rate').value),
    },
    wearable_device_data: {
      steps: Number(document.getElementById('steps').value),
      sleep_hours: Number(document.getElementById('sleep_hours').value),
      stress_level: Number(document.getElementById('stress_level').value),
    }
  };
}

function renderResponse(data) {
  output.textContent = JSON.stringify(data, null, 2);
}

form.addEventListener('submit', async (event) => {
  event.preventDefault();
  const patient = serializePatient();

  output.textContent = 'Processing patient data...';

  try {
    const response = await fetch('/api/patient', {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify(patient),
    });

    if (!response.ok) {
      const errorData = await response.json();
      output.textContent = `Error: ${errorData.detail || response.statusText}`;
      return;
    }

    const data = await response.json();
    renderResponse(data);
  } catch (error) {
    output.textContent = `Network error: ${error.message}`;
  }
});
