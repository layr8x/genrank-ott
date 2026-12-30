import React, {useState} from 'react';
import {Collapsible} from '@astryxdesign/core/Collapsible';

/* ── 데이터 출처·기술 상세 (Astryx Collapsible) ─────────────
   SSR <details> 안에 들어 있던 .tech__src 내용을 그대로 받아 접어 둔다. */
export default function DataApp({techHtml}) {
  const [open, setOpen] = useState(false);
  return (
    <Collapsible
      trigger={<span className="tech__sum">데이터 출처·기술 상세 보기</span>}
      isOpen={open}
      onOpenChange={setOpen}
    >
      <div className="tech__body" dangerouslySetInnerHTML={{__html: techHtml || ''}} />
    </Collapsible>
  );
}
