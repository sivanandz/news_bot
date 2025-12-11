# Indian Stock News Scanner - Web UI

Modern glassmorphism web interface for the stock news scanner.

## Features

- 🎨 Glassmorphism design with dark mode
- ✨ 3D hover effects with sheen animation
- 📊 Real-time news feed with sentiment analysis
- 🎯 Live statistics dashboard
- 📱 Responsive design
- ⚡ Auto-refreshes every 30 seconds

## Tech Stack

- **Next.js 15** with App Router
- **TypeScript**
- **Tailwind CSS** + shadcn/ui components
- **SQLite** for database access

## Getting Started

1. Install dependencies:

```bash
cd web
npm install
```

2. Run the development server:

```bash
npm run dev
```

3. Open [http://localhost:3000](http://localhost:3000)

## Design System

### Colors

- **Primary**: Blue (#3B82F6)
- **Accent**: Green (#22C55E)  
- **Background**: Dark slate (#0F172A, #1E293B)
- **No Purple/Pink** as requested

### Effects

- Glassmorphism with backdrop blur
- 3D transform on hover
- Sheen sweep animation
- Drop shadows for depth
- Floating animations

### Sentiment Colors

- 📈 **Positive**: Green (rgb(34, 197, 94))
- 📉 **Negative**: Red (rgb(239, 68, 68))
- 📊 **Neutral**: Yellow (rgb(234, 179, 8))

## Project Structure

```
web/
├── app/
│   ├── api/news/route.ts    # API endpoint
│   ├── globals.css           # Glassmorphism styles
│   └── page.tsx              # Main page
├── components/
│   ├── ui/                   # shadcn components
│   └── NewsCard.tsx          # News card component
└── lib/
    └── utils.ts              # Utilities
```

## Notes

- The API endpoint connects to the Python backend's SQLite database
- Database path is `../../news_bot.db` relative to the web directory
- Auto-refreshes news every 30 seconds
- Supports up to 50 recent news items
