import { defineConfig } from "vite";
import react from "@vitejs/plugin-react";
/**
 * Vite configuration for the MYPRODUCT React shell (dev server port from env default).
 */
export default defineConfig({
    plugins: [react()],
    server: {
        port: Number(process.env.VITE_DEV_PORT ?? 5173),
        host: true,
    },
});
