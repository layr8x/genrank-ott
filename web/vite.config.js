import { defineConfig } from 'vite';
import react from '@vitejs/plugin-react';
import path from 'node:path';

export default defineConfig({
  plugins: [react()],
  define: { 'process.env.NODE_ENV': '"production"' },
  build: {
    outDir: path.resolve(__dirname, '../assets/bundle'),
    emptyOutDir: true,
    cssCodeSplit: false,
    rollupOptions: {
      input: path.resolve(__dirname, 'src/main.jsx'),
      output: {
        inlineDynamicImports: true,
        entryFileNames: 'genrank.js',
        chunkFileNames: 'chunk-[name].js',
        assetFileNames: (info) => {
          const n = info.name || '';
          if (n.endsWith('.css')) return 'genrank.css';
          return 'assets/[name][extname]';
        },
        manualChunks: undefined,
      },
      preserveEntrySignatures: 'allow-extension',
    },
  },
});
