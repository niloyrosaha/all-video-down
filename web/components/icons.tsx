const Icon = ({ d, size = 20 }: { d: string; size?: number }) => (
  <svg width={size} height={size} viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2" strokeLinecap="round" strokeLinejoin="round" aria-hidden="true"><path d={d} /></svg>
);
export const Down = () => <Icon d="M12 3v13m0 0 5-5m-5 5-5-5M5 21h14" />;
export const LinkIcon = () => <Icon d="M10 14a4 4 0 0 0 6 .4l3-3a4 4 0 0 0-5.7-5.7L12 7M14 10a4 4 0 0 0-6-.4l-3 3a4 4 0 0 0 5.7 5.7L12 17" />;
export const Next = () => <Icon d="M5 12h14m-6-6 6 6-6 6" size={18} />;
export const Check = () => <Icon d="m5 12.5 4.5 4.5L19 7.5" size={18} />;
export const Mark = () => (
  <svg width="32" height="32" viewBox="0 0 32 32" aria-hidden="true"><rect width="32" height="32" rx="9" fill="#a8e64c" /><path d="M16 7v11m0 0 5-5m-5 5-5-5M9 24h14" fill="none" stroke="#0b1404" strokeWidth="3" strokeLinecap="round" strokeLinejoin="round" /></svg>
);
