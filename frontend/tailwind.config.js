/** @type {import('tailwindcss').Config} */
export default {
  content: [
    "./index.html",
    "./src/**/*.{js,ts,jsx,tsx}",
  ],
  theme: {
    extend: {
      colors: {
        // 主绿色 - 五音疗愈品牌色（参考视频风格）
        primary: {
          50: '#f0f7e8',
          100: '#dcedc8',
          200: '#bbd9a0',
          300: '#8fbf6b',
          400: '#6da846',
          500: '#4a8c3f',   // 主绿
          600: '#3a7331',   // 深绿
          700: '#2d5a26',
          800: '#234220',
          900: '#1a331a',
        },
        // 浅米色背景
        cream: {
          50: '#FFFCF2',
          100: '#FFF8E7',
          200: '#FBF1D9',
        },
        // 状态色
        status: {
          stable: '#7FB069',   // 绿色
          mild: '#E6B85C',     // 黄色
          moderate: '#E07A5F', // 橙色
          severe: '#C0392B',   // 红色
        }
      },
      fontFamily: {
        sans: ['"PingFang SC"', '"Microsoft YaHei"', 'system-ui', 'sans-serif'],
        serif: ['"Songti SC"', 'SimSun', 'serif']
      },
      animation: {
        'float': 'float 3s ease-in-out infinite',
        'fade-in': 'fadeIn 0.6s ease-in',
        'slide-up': 'slideUp 0.5s ease-out'
      },
      keyframes: {
        float: {
          '0%, 100%': { transform: 'translateY(0)' },
          '50%': { transform: 'translateY(-10px)' }
        },
        fadeIn: {
          '0%': { opacity: 0 },
          '100%': { opacity: 1 }
        },
        slideUp: {
          '0%': { opacity: 0, transform: 'translateY(20px)' },
          '100%': { opacity: 1, transform: 'translateY(0)' }
        }
      }
    },
  },
  plugins: [],
}
