import { deckyPlugin } from '@decky/frontend-rollup';
import commonjs from '@rollup/plugin-commonjs';
import json from '@rollup/plugin-json';
import { nodeResolve } from '@rollup/plugin-node-resolve';
import replace from '@rollup/plugin-replace';
import typescript from '@rollup/plugin-typescript';
import importCss from 'rollup-plugin-import-css';
import { defineConfig } from 'rollup';

// Rollup 构建配置：将 React + TypeScript 前端打包为 Decky 插件可用的单文件 JS
export default defineConfig({
  // 入口文件：插件注册入口
  input: './src/index.tsx',
  // 输出配置：打包到 dist/index.js，使用 IIFE 格式
  output: {
    file: 'dist/index.js',
    format: 'iife',
    sourcemap: false,
    inlineDynamicImports: true,
  },
  // 插件链：处理各类模块和资源
  plugins: [
    // 替换环境变量
    replace({
      preventAssignment: true,
      values: {
        'process.env.NODE_ENV': JSON.stringify('production'),
      },
    }),
    // 解析 Node 模块
    nodeResolve({
      browser: true,
    }),
    // 支持 CommonJS 模块
    commonjs(),
    // 编译 TypeScript
    typescript({
      compilerOptions: {
        jsx: 'react-jsx',
        module: 'esnext',
        target: 'es2020',
        moduleResolution: 'node',
        lib: ['es2020', 'dom'],
        esModuleInterop: true,
        skipLibCheck: true,
        declaration: false,
        sourceMap: false,
      },
    }),
    // 支持 CSS 导入
    importCss(),
    // 支持 JSON 导入
    json(),
    // Decky 前端构建插件（处理 @decky/ui 和 @decky/api 的外部化）
    deckyPlugin(),
  ],
});
