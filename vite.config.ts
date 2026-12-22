import { defineConfig } from 'vite';
export default defineConfig({ server: { port: 5847, strictPort: true, host: '127.0.0.1', watch: { ignored: ['**/blender/**','**/recordings/**','**/output/**','**/.cache/**','**/tools/**'] } }, build: { target: 'es2022', chunkSizeWarningLimit: 2000 } });
