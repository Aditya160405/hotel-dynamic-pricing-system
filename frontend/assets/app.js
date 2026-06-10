const form = document.querySelector("#forecastForm");
const eventInput = form.elements.event_score;
const eventValue = document.querySelector("#eventValue");
const apiStatus = document.querySelector("#apiStatus");
const historyBody = document.querySelector("#historyBody");
const history = [];

const formatMoney = (value) =>
  new Intl.NumberFormat("en-US", { style: "currency", currency: "USD", maximumFractionDigits: 0 }).format(value);

const setStatus = (online) => {
  apiStatus.classList.toggle("online", online);
  apiStatus.lastChild.textContent = online ? " API online" : " Demo mode";
};

const readPayload = () => ({
  hotel_id: form.elements.hotel_id.value,
  room_type: form.elements.room_type.value,
  stay_date: form.elements.stay_date.value,
  current_bookings: Number(form.elements.current_bookings.value),
  room_capacity: Number(form.elements.room_capacity.value),
  days_until_arrival: Number(form.elements.days_until_arrival.value),
  base_rate: Number(form.elements.base_rate.value),
  competitor_rate: Number(form.elements.competitor_rate.value) || null,
  event_score: Number(form.elements.event_score.value),
});

const demoForecast = (payload) => {
  const currentOccupancy = payload.current_bookings / payload.room_capacity;
  const projected = Math.min(0.99, currentOccupancy + Math.min(0.18, payload.days_until_arrival / 365) + payload.event_score * 0.12);
  const highDemand = projected >= 0.75;
  const competitorSupport = payload.competitor_rate && payload.competitor_rate > payload.base_rate;
  const rate = payload.base_rate * (highDemand ? 1.18 : projected < 0.45 ? 0.9 : 1);
  return {
    hotel_id: payload.hotel_id,
    room_type: payload.room_type,
    stay_date: payload.stay_date,
    predicted_occupancy: Number(projected.toFixed(4)),
    recommended_rate: Number((competitorSupport ? rate * 1.04 : rate).toFixed(2)),
    pricing_reason: highDemand ? "High expected demand with competitor support" : "Balanced demand",
  };
};

const requestForecast = async (payload) => {
  try {
    const response = await fetch("/forecast", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify(payload),
    });
    if (!response.ok) throw new Error("Forecast request failed");
    setStatus(true);
    return response.json();
  } catch {
    setStatus(false);
    return demoForecast(payload);
  }
};

const updateBars = (payload, result) => {
  const maxRate = Math.max(payload.base_rate, payload.competitor_rate || 0, result.recommended_rate, 1);
  const barWidth = (value) => `${Math.max(8, (value / maxRate) * 100)}%`;

  document.querySelector("#baseBar").style.width = barWidth(payload.base_rate);
  document.querySelector("#competitorBar").style.width = barWidth(payload.competitor_rate || payload.base_rate);
  document.querySelector("#recommendedBar").style.width = barWidth(result.recommended_rate);
  document.querySelector("#baseRateLabel").textContent = formatMoney(payload.base_rate);
  document.querySelector("#competitorRateLabel").textContent = formatMoney(payload.competitor_rate || payload.base_rate);
  document.querySelector("#recommendedRateLabel").textContent = formatMoney(result.recommended_rate);
};

const renderHistory = () => {
  if (!history.length) {
    historyBody.innerHTML = '<tr><td colspan="5">No forecasts yet</td></tr>';
    return;
  }

  historyBody.innerHTML = history
    .slice(0, 6)
    .map(
      (item) => `
        <tr>
          <td>${item.hotel_id}</td>
          <td>${item.room_type}</td>
          <td>${item.stay_date}</td>
          <td>${Math.round(item.predicted_occupancy * 100)}%</td>
          <td>${formatMoney(item.recommended_rate)}</td>
        </tr>
      `,
    )
    .join("");
};

const renderResult = (payload, result) => {
  const occupancyPercent = Math.round(result.predicted_occupancy * 100);
  const delta = result.recommended_rate - payload.base_rate;
  const demandLabel = occupancyPercent >= 90 ? "Sellout Risk" : occupancyPercent >= 75 ? "High" : occupancyPercent <= 45 ? "Soft" : "Balanced";

  document.querySelector("#occupancyValue").textContent = `${occupancyPercent}%`;
  document.querySelector("#occupancyBar").style.width = `${occupancyPercent}%`;
  document.querySelector("#rateValue").textContent = formatMoney(result.recommended_rate);
  document.querySelector("#rateDelta").textContent = `${delta >= 0 ? "+" : ""}${formatMoney(delta).replace("$-", "-$")} vs base rate`;
  document.querySelector("#demandValue").textContent = demandLabel;
  document.querySelector("#reasonValue").textContent = result.pricing_reason;

  updateBars(payload, result);
  history.unshift(result);
  renderHistory();
};

const submitForecast = async () => {
  const payload = readPayload();
  const result = await requestForecast(payload);
  renderResult(payload, result);
};

eventInput.addEventListener("input", () => {
  eventValue.textContent = Number(eventInput.value).toFixed(2);
});

form.addEventListener("submit", async (event) => {
  event.preventDefault();
  await submitForecast();
});

document.querySelector("#resetButton").addEventListener("click", () => {
  form.reset();
  eventValue.textContent = Number(eventInput.value).toFixed(2);
});

document.querySelector("#clearHistory").addEventListener("click", () => {
  history.splice(0, history.length);
  renderHistory();
});

fetch("/health")
  .then((response) => setStatus(response.ok))
  .catch(() => setStatus(false));

submitForecast();

