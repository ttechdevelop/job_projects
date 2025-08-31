const fetchMixin = {
    data() {
        return {
            loading: false // Centralized loading state for components
        };
    },
    methods: {
        async apiRequest(method, endpoint, data = null) {
            this.loading = true; // Set loading to true before request
            const url = `${location.protocol}//${document.domain}:${location.port}${endpoint}`;
            const options = {
                method: method,
                headers: {
                    'Content-Type': 'application/json',
                },
            };

            if (data) {
                options.body = JSON.stringify(data);
            }

            try {
                const response = await fetch(url, options);
                if (!response.ok) {
                    // If response is not OK (e.g., 4xx or 5xx status)
                    const errorBody = await response.text(); // Try to get text response
                    console.error(`HTTP error! Status: ${response.status}, Body: ${errorBody}`);
                    throw new Error(`Ошибка: ${response.status} - ${errorBody || response.statusText}`);
                }

                // Check if response has content and is JSON before parsing
                const contentType = response.headers.get("content-type");
                if (contentType && contentType.indexOf("application/json") !== -1) {
                    return await response.json();
                } else {
                    // No JSON content, just return success status or a simple object
                    return {};
                }
            } catch (error) {
                console.error("API request failed:", error);
                alert("Ошибка запроса: " + error.message); // User-friendly alert
                throw error; // Re-throw to allow component-specific error handling if needed
            } finally {
                this.loading = false; // Always set loading to false after request
            }
        }
    }
};