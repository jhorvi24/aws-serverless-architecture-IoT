// IoT Dashboard Configuration
// This is the ONLY file you need to edit to switch API endpoints or default settings
// Simply update the values below and refresh your browser

const APP_CONFIG = {
    // API Gateway base URL - update this to point to your API
    // Endpoint: /datasensors?device_id={id}&limit={number}
    // Lambda returns: { count: number, data: [{device_id, timestamp, temperature, humidity}] }
    apiBaseUrl: "https://ysiflr9y08.execute-api.us-east-1.amazonaws.com",
    
    // Default device ID to select on page load
    defaultDeviceId: "esp32_01",
    
    // Number of records to fetch from Timestream
    pageLimit: 100,
    
    // Auto-refresh settings
    autoRefresh: {
        enabled: true,                    // Enable/disable auto-refresh
        intervalSeconds: 30,              // Refresh interval in seconds
        latestDataOnly: true,             // Only refresh latest data (not full history)
        pauseOnError: true                // Pause auto-refresh if API errors occur
    },
    
    // Available device IDs for the dropdown (add more as needed)
    availableDevices: [
        "esp32_01",
        "esp32_02", 
        "esp32_03"
    ]
};

// Export for use in other modules
if (typeof module !== 'undefined' && module.exports) {
    module.exports = APP_CONFIG;
}