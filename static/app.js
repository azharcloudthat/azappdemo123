async function getWeather(cityName, { signal } = {}) {
  if (typeof cityName !== 'string' || !cityName.trim()) {
    throw new Error('Enter a city name.');
  }

  const params = new URLSearchParams({ city: cityName.trim() });
  const response = await fetch(`/weather?${params}`, { signal });
  const data = await response.json();

  if (!response.ok) {
    throw new Error(data.error || `Weather request failed (${response.status}).`);
  }

  return data;
}