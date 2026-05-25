import { useEffect, useState, type RefObject } from 'react';

/** Returns true once `ref` enters the viewport (with optional rootMargin). */
export function useInView(ref: RefObject<Element>, rootMargin = '0px'): boolean {
  const [inView, setInView] = useState(false);

  useEffect(() => {
    if (!ref.current || inView) return;
    const observer = new IntersectionObserver(
      ([entry]) => {
        if (entry.isIntersecting) {
          setInView(true);
          observer.disconnect();
        }
      },
      { rootMargin, threshold: 0.01 },
    );
    observer.observe(ref.current);
    return () => observer.disconnect();
  }, [ref, rootMargin, inView]);

  return inView;
}
