import Link from "next/link";

export default function Home() {
  return (
    <div className="min-h-screen bg-black text-white font-sans selection:bg-purple-500 selection:text-white">
      {/* Background Grid */}
      <div className="fixed inset-0 bg-[linear-gradient(to_right,#80808012_1px,transparent_1px),linear-gradient(to_bottom,#80808012_1px,transparent_1px)] bg-[size:24px_24px] pointer-events-none -z-20" />
      <div className="fixed inset-0 bg-gradient-to-t from-black via-transparent to-black pointer-events-none -z-10" />

      {/* Navigation */}
      <nav className="fixed w-full z-50 bg-black/50 backdrop-blur-md border-b border-white/10">
        <div className="max-w-7xl mx-auto px-6 h-16 flex items-center justify-between">
          <Link href="/" className="text-xl font-bold bg-clip-text text-transparent bg-gradient-to-r from-blue-400 to-purple-600 hover:opacity-80 transition">
            Stock Aura
          </Link>
          <div className="space-x-8 text-sm font-medium text-gray-300">
            <Link href="#how-it-works" className="hover:text-white transition">How it Works</Link>
            <Link href="#features" className="hover:text-white transition">Features</Link>
            <Link href="/download" className="hover:text-white transition">Download</Link>
            <Link href="/api/auth/signin" className="px-4 py-2 bg-white/10 rounded-full hover:bg-white/20 transition text-white">
              Login / Dashboard
            </Link>
          </div>
        </div>
      </nav>

      {/* Hero Section */}
      <section className="relative pt-32 pb-20 flex flex-col items-center text-center overflow-hidden px-4">
        {/* Glow Effect */}
        <div className="absolute top-0 left-1/2 -translate-x-1/2 w-[600px] h-[400px] bg-purple-600/20 rounded-full blur-[100px] -z-10" />

        <div className="inline-flex items-center gap-2 px-3 py-1 rounded-full bg-white/5 border border-white/10 mb-8 animate-fade-in-up">
          <span className="relative flex h-2 w-2">
            <span className="animate-ping absolute inline-flex h-full w-full rounded-full bg-green-400 opacity-75"></span>
            <span className="relative inline-flex rounded-full h-2 w-2 bg-green-500"></span>
          </span>
          <span className="text-xs font-medium text-gray-400">v3.0 Now Available</span>
        </div>

        <h1 className="text-5xl md:text-8xl font-bold tracking-tight mb-6 max-w-4xl leading-tight">
          Invest with <br />
          <span className="bg-clip-text text-transparent bg-gradient-to-r from-blue-400 via-purple-500 to-pink-500">
            99% Confidence
          </span>
        </h1>

        <p className="text-lg md:text-xl text-gray-400 max-w-2xl mb-10 leading-relaxed">
          The first AI Investment Agent powered by <strong>Multi-Factor LSTM models</strong>.
          It doesn't just predict price; it understands <span className="text-white border-b border-purple-500/50">Market Context</span>.
        </p>

        <div className="flex gap-4 mb-20">
          <Link href="/download" className="px-8 py-4 bg-white text-black rounded-full font-bold hover:scale-105 transition hover:shadow-[0_0_20px_rgba(255,255,255,0.3)]">
            Download for Windows
          </Link>
          <Link href="#demo" className="px-8 py-4 bg-white/5 backdrop-blur-sm border border-white/10 rounded-full font-bold hover:bg-white/10 transition">
            See it in Action
          </Link>
        </div>

        {/* Mock Monitor */}
        <div id="demo" className="relative w-full max-w-5xl rounded-xl border border-white/10 shadow-2xl bg-[#0a0a0a] overflow-hidden text-left font-mono text-sm leading-relaxed">

          {/* Window Header */}
          <div className="h-10 bg-[#1a1a1a] border-b border-white/5 flex items-center px-4 space-x-2">
            <div className="w-3 h-3 rounded-full bg-[#FF5F56]" />
            <div className="w-3 h-3 rounded-full bg-[#FFBD2E]" />
            <div className="w-3 h-3 rounded-full bg-[#27C93F]" />
            <div className="ml-4 text-xs text-gray-500 flex-1 text-center">Stock Aura Agent — v3.0</div>
          </div>

          {/* Terminal Content */}
          <div className="p-6 md:p-10 space-y-4">
            <div className="text-gray-400">
              <span className="text-green-400">user@desktop</span>:~$ <span className="text-white">analyze AAPL</span>
            </div>

            <div className="pl-4 border-l-2 border-purple-500/30 space-y-2">
              <div className="text-blue-400">[SYSTEM] Initializing Multi-Factor Analysis...</div>
              <div className="text-gray-400">Checking SMA-50 vs SMA-200 Trend... <span className="text-green-500">BULLISH</span></div>
              <div className="text-gray-400">Analyzing RSI (14-day) Divergence... <span className="text-yellow-500">NEUTRAL (54.2)</span></div>
              <div className="text-gray-400">Running LSTM Prediction Engine (Epochs: 50)... <span className="text-green-500">DONE</span></div>
            </div>

            <div className="p-4 bg-white/5 rounded border border-white/10 mt-4">
              <div className="text-purple-300 font-bold mb-2">&lt;REPORT GENERATED&gt;</div>
              <div className="text-gray-200">
                <strong>DECISION:</strong> <span className="text-green-400 bg-green-900/30 px-2 py-0.5 rounded">STRONG BUY</span> (Confidence: 94.2%)
              </div>
              <div className="text-gray-400 mt-2 text-xs">
                Reasoning: Price successfully retested the 50-day moving average on high volume.
                LSTM forecasts a 4.5% upside breakout in the next 48 hours.
              </div>
            </div>

            <div className="animate-pulse text-gray-500">
              _
            </div>
          </div>
        </div>
      </section>

      {/* How it Works */}
      <section id="how-it-works" className="py-20 bg-white/5 border-y border-white/5">
        <div className="max-w-7xl mx-auto px-6">
          <h2 className="text-3xl font-bold mb-12 text-center">How It Works</h2>
          <div className="grid md:grid-cols-3 gap-12">
            <Step
              num="01"
              title="Download & Login"
              desc="Get the desktop client and log in with your account. Your history syncs to the cloud automatically."
            />
            <Step
              num="02"
              title="Ask Anything"
              desc="Type 'Analyze TSLA' or speak to it. You can even show it screenshots of your charts."
            />
            <Step
              num="03"
              title="Profit with Precision"
              desc="Receive instant, data-backed reports with a simplified 'Buy/Sell/Hold' verdict."
            />
          </div>
        </div>
      </section>

      {/* Features Grid */}
      <section id="features" className="py-32 px-6 max-w-7xl mx-auto">
        <h2 className="text-4xl font-bold mb-16 text-center">Engineered for Alpha</h2>
        <div className="grid md:grid-cols-3 gap-8">
          <FeatureCard
            title="Deep Learning Core"
            desc="Uses LSTM neural networks analyzing 5+ years of historical data including RSI, MACD, and Volume."
          />
          <FeatureCard
            title="Confidence Scoring"
            desc="The agent only speaks when it's >90% confident. No more ambiguous advice."
          />
          <FeatureCard
            title="Real-Time Vision"
            desc="Show it your charts. It sees what you see and explains complex patterns instantly."
          />
        </div>
      </section>

      {/* Footer */}
      <footer className="py-10 border-t border-white/10 text-center text-gray-500 text-sm">
        <p>© 2025 Stock Aura AI. All rights reserved.</p>
      </footer>
    </div>
  );
}

function FeatureCard({ title, desc }: { title: string, desc: string }) {
  return (
    <div className="p-8 rounded-2xl bg-white/5 border border-white/10 hover:border-purple-500/50 transition duration-500 group cursor-default">
      <div className="w-12 h-12 rounded-full bg-purple-500/10 flex items-center justify-center mb-6 group-hover:scale-110 transition">
        <div className="w-2 h-2 rounded-full bg-purple-400 group-hover:shadow-[0_0_10px_purple] transition" />
      </div>
      <h3 className="text-xl font-bold mb-4 group-hover:text-purple-300 transition">{title}</h3>
      <p className="text-gray-400 leading-relaxed text-sm">{desc}</p>
    </div>
  )
}

function Step({ num, title, desc }: { num: string, title: string, desc: string }) {
  return (
    <div className="text-center">
      <div className="text-4xl font-bold text-white/10 mb-4">{num}</div>
      <h3 className="text-xl font-bold mb-2">{title}</h3>
      <p className="text-gray-400 text-sm">{desc}</p>
    </div>
  )
}
