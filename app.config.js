// Extends app.json. Set EXPO_BASE_URL (e.g. /apps/hidayah) to serve the web
// build from a sub-path, as the portfolio demo does.
module.exports = ({ config }) => ({
  ...config,
  experiments: {
    ...config.experiments,
    ...(process.env.EXPO_BASE_URL ? { baseUrl: process.env.EXPO_BASE_URL } : {}),
  },
});
