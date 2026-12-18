const { useState, useEffect, useRef } = React;

const TRANSLATIONS = {
  'en-US': { title: "Senior Voice Assistant", tabVoice: "🎙️ Voice Hub", tabReminders: "💊 Reminders", tabTimer: "⏱️ Timer", tabEmergency: "🚨 SOS", tabApps: "📱 Apps", tabDb: "🗄️ Database", tabSettings: "⚙️ Settings" },
  'te-IN': { title: "వయోవృద్ధుల వాయిస్ అసిస్టెంట్", tabVoice: "🎙️ వాయిస్ హబ్", tabReminders: "💊 రిమైండర్లు", tabTimer: "⏱️ టైమర్", tabEmergency: "🚨 SOS", tabApps: "📱 యాప్‌లు", tabDb: "🗄️ డేటాబేస్", tabSettings: "⚙️ సెట్టింగ్‌లు" },
  'kn-IN': { title: "ಹಿರಿಯ ನಾಗರಿಕರ ಧ್ವನಿ ಸಹಾಯಕ", tabVoice: "🎙️ ವಾಯ್ಸ್ ಹಬ್", tabReminders: "💊 ರಿಮೈಂಡರ್", tabTimer: "⏱️ ಟೈಮರ್", tabEmergency: "🚨 SOS", tabApps: "📱 ಆಪ್‌ಗಳು", tabDb: "🗄️ ಡೇಟಾಬೇಸ್", tabSettings: "⚙️ ಸೆಟ್ಟಿಂಗ್‌ಗಳು" },
  'hi-IN': { title: "वरिष्ठ नागरिक आवाज़ सहायक", tabVoice: "🎙️ वॉइस हब", tabReminders: "💊 रिमाइंडर्स", tabTimer: "⏱️ टाइमर", tabEmergency: "🚨 SOS", tabApps: "📱 ऐप्स", tabDb: "🗄️ डेटाबेस", tabSettings: "⚙️ सेटिंग्स" }
};

const ALL_APPS = [
  { name: "Instagram", icon: "📸", color: "#E1306C", url: "https://www.instagram.com" },
  { name: "Facebook", icon: "📘", color: "#1877F2", url: "https://www.facebook.com" },
  { name: "WhatsApp", icon: "💬", color: "#25D366", url: "https://web.whatsapp.com" },
  { name: "Play Store", icon: "🛍️", color: "#01875F", url: "https://play.google.com" },
  { name: "Photos", icon: "🖼️", color: "#EA4335", url: "https://photos.google.com" },
  { name: "Google Maps", icon: "🗺️", color: "#4285F4", url: "https://maps.google.com" },
  { name: "YouTube", icon: "▶️", color: "#FF0000", url: "https://www.youtube.com" }
];

function App() {
  const [activeTab, setActiveTab] = useState('voice');
  const [language, setLanguage] = useState('en-US');
  const [isListening, setIsListening] = useState(false);
  const [responseMsg, setResponseMsg] = useState('Hello! Tap mic to speak.');
  const [reminders, setReminders] = useState([]);
  const [contacts, setContacts] = useState([]);
  const [dbData, setDbData] = useState(null);

  const t = TRANSLATIONS[language] || TRANSLATIONS['en-US'];

  useEffect(() => {
    fetch('/api/reminders').then(r=>r.json()).then(setReminders).catch(()=>{});
    fetch('/api/contacts').then(r=>r.json()).then(setContacts).catch(()=>{});
    fetch('/api/db/all').then(r=>r.json()).then(setDbData).catch(()=>{});
  }, []);

  const speak = (text) => {
    if (!('speechSynthesis' in window)) return;
    window.speechSynthesis.cancel();
    const u = new SpeechSynthesisUtterance(text);
    u.lang = language;
    window.speechSynthesis.speak(u);
  };

  const processCmd = async (cmd) => {
    setResponseMsg("Processing...");
    try {
      const res = await fetch('/api/voice/process', {
        method: 'POST', headers: {'Content-Type': 'application/json'},
        body: JSON.stringify({ command: cmd, lang: language })
      });
      if (res.ok) {
        const r = await res.json();
        setResponseMsg(r.speech_response);
        speak(r.speech_response);
        if (r.action === 'open_tab') setActiveTab(r.data.tab);
        if (r.action === 'open_app') window.open(r.data.url, '_blank');
        if (r.action === 'add_reminder') fetch('/api/reminders').then(x=>x.json()).then(setReminders);
      }
    } catch(e) { setResponseMsg("I heard: " + cmd); }
  };

  const startMic = () => {
    const SR = window.SpeechRecognition || window.webkitSpeechRecognition;
    if (!SR) return alert("Speech recognition not supported.");
    const rec = new SR();
    rec.lang = language;
    rec.onstart = () => setIsListening(true);
    rec.onresult = (e) => processCmd(e.results[0][0].transcript);
    rec.onend = () => setIsListening(false);
    rec.start();
  };

  return (
    <div className="app-container">
      <header className="app-header" style={{display:'flex', justifyContent:'space-between', padding:'16px', background:'#fff', borderRadius:'16px'}}>
        <h2>🎙️ {t.title}</h2>
        <select value={language} onChange={e=>setLanguage(e.target.value)} style={{fontSize:'18px', padding:'8px'}}>
          <option value="en-US">🇺🇸 English</option>
          <option value="te-IN">🇮🇳 తెలుగు</option>
          <option value="kn-IN">🇮🇳 ಕನ್ನಡ</option>
          <option value="hi-IN">🇮🇳 हिंदी</option>
        </select>
      </header>

      <nav style={{display:'flex', gap:'10px', margin:'16px 0'}}>
        {['voice','reminders','emergency','apps','db'].map(tab => (
          <button key={tab} onClick={()=>setActiveTab(tab)} style={{padding:'12px 20px', borderRadius:'12px', background: activeTab===tab ? '#2563eb' : '#fff', color: activeTab===tab ? '#fff' : '#000', fontWeight:'bold'}}>
            {t['tab' + tab.charAt(0).toUpperCase() + tab.slice(1)]}
          </button>
        ))}
      </nav>

      {activeTab === 'voice' && (
        <div style={{textAlign:'center', background:'#fff', padding:'40px', borderRadius:'20px'}}>
          <button onClick={startMic} style={{fontSize:'60px', width:'120px', height:'120px', borderRadius:'60px', background: isListening ? '#ef4444' : '#2563eb', color:'#fff', border:'none', cursor:'pointer'}}>🎙️</button>
          <h3>{isListening ? "Listening..." : "Tap Mic to Speak"}</h3>
          <p style={{fontSize:'22px', fontWeight:'bold', marginTop:'20px'}}>{responseMsg}</p>
        </div>
      )}

      {activeTab === 'reminders' && (
        <div style={{background:'#fff', padding:'24px', borderRadius:'20px'}}>
          <h3>📋 Saved Reminders</h3>
          {reminders.map(r => (
            <div key={r.id} style={{padding:'12px', borderBottom:'1px solid #ccc', display:'flex', justifyContent:'space-between'}}>
              <span><b>{r.title}</b> at {r.time} ({r.category})</span>
              <button onClick={()=>speak(`${r.title} at ${r.time}`)}>🔊 Listen</button>
            </div>
          ))}
        </div>
      )}

      {activeTab === 'apps' && (
        <div style={{display:'grid', gridTemplateColumns:'repeat(auto-fit, minmax(140px, 1fr))', gap:'16px'}}>
          {ALL_APPS.map(a => (
            <a key={a.name} href={a.url} target="_blank" style={{textDecoration:'none', textAlign:'center', background:'#fff', padding:'20px', borderRadius:'16px', color:'#000'}}>
              <div style={{fontSize:'40px'}}>{a.icon}</div>
              <b>{a.name}</b>
            </a>
          ))}
        </div>
      )}

      {activeTab === 'db' && (
        <div style={{background:'#fff', padding:'24px', borderRadius:'20px'}}>
          <h3>🗄️ SQLite Database</h3>
          <a href="/api/db/download" download="voice_assistant.db" style={{display:'inline-block', padding:'10px 20px', background:'#16a34a', color:'#fff', textDecoration:'none', borderRadius:'10px'}}>⬇️ Download voice_assistant.db</a>
        </div>
      )}
    </div>
  );
}

ReactDOM.render(<App />, document.getElementById('app'));
