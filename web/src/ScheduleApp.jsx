import React, {useCallback, useEffect, useState} from 'react';
import {buildSchedule, channelRule} from './schedule.js';
import {addOttKey, effective, useStore} from './store.js';
import {modeInfo} from './court.js';
import {IconTv, IconClock, IconCheck} from './icons.jsx';

/* v17 — 제3막 「내 OTT 7일 TV 편성표」 (React 아일랜드).
   scripts/court.py schedule_html · scripts/schedule.py build_schedule 과 같은 DOM·같은 문장·같은 숫자.
   v18.0 — 판결 모드 연동:
     · 무죄 [본전 회수 모드]: 머리 배지·카피 전환 + 「정주행 체크리스트 — 이번 주 바로 볼 N편」(1탭 체크, gr-ott:binge_v1)
     · 유죄 [해지 집행 모드]: 「해지 전 마지막 편성」 카피
     · G1 중복 보유 시 채널 우선순위 1줄 안내(channelRule) */
const BINGE_KEY = 'gr-ott:binge_v1';

function loadBinge() {
  try {
    const raw = localStorage.getItem(BINGE_KEY);
    const arr = raw ? JSON.parse(raw) : [];
    return Array.isArray(arr) ? arr.filter((x) => typeof x === 'string') : [];
  } catch (e) {
    return [];
  }
}

function whereLine(it) {
  if (it.on) {
    return (
      <p className="sprog__ch sprog__ch--on">
        <i className={`chip__dot chip__dot--${it.channelKey}`} aria-hidden="true" />
        {it.channel}
      </p>
    );
  }
  if (it.ytFree && !it.has.length) {
    return <p className="sprog__ch sprog__ch--yt">유튜브에서 무료로 볼 수 있어요</p>;
  }
  if (it.has.length) {
    return <p className="sprog__ch sprog__ch--off">{it.has.join(' · ')}에 있음</p>;
  }
  if (it.ytFree) {
    return <p className="sprog__ch sprog__ch--yt">유튜브에서 무료로 볼 수 있어요</p>;
  }
  return <p className="sprog__ch sprog__ch--none">국내 OTT에서 볼 수 없어요</p>;
}

function Prog({it, wide}) {
  return (
    <article className={'sprog' + (wide ? ' sprog--wide' : '')} data-state={it.on ? 'on' : 'off'} data-work={it.workId} data-part={it.part}>
      <figure className="sprog__poster">
        {it.poster ? <img src={it.poster} alt={`「${it.title}」 포스터`} width="500" height="750" loading="lazy" decoding="async" /> : null}
        {it.on ? null : <span className="sprog__stamp">결방</span>}
      </figure>
      <div className="sprog__body">
        <p className="sprog__meta">
          <b>{it.time}</b> {it.part} · {it.category}
        </p>
        <h3 className="sprog__t">{it.title}</h3>
        {whereLine(it)}
        <a className="sprog__src" href={it.genrankUrl} target="_blank" rel="noopener noreferrer">
          GenRank 원문 <span aria-hidden="true">↗</span>
        </a>
      </div>
    </article>
  );
}

export default function ScheduleApp({ds}) {
  const st = useStore();
  const eff = effective(st);
  const m = buildSchedule(ds, eff.otts, eff.none);
  const mode = modeInfo(st.verdict, 0, 0, m.airing, m.total);
  const [binge, setBinge] = useState(() => loadBinge());
  useEffect(() => {
    setBinge(loadBinge());
  }, [st.verdict]);
  const toggleBinge = useCallback((id) => {
    setBinge((prev) => {
      const next = prev.indexOf(id) >= 0 ? prev.filter((x) => x !== id) : prev.concat(id);
      try {
        localStorage.setItem(BINGE_KEY, JSON.stringify(next));
      } catch (e) {
        /* ignore */
      }
      return next;
    });
  }, []);
  const mainDays = m.days.map((d) => ({day: d.day, item: d.items.find((it) => it.part === '본방송') || d.items[0]}));
  const extras = m.items.filter((it) => it.part !== '본방송');
  const airing = m.items.filter((it) => it.on);
  const doneN = airing.filter((it) => binge.indexOf(it.workId) >= 0).length;

  return (
    <section className="sched" id="schedule" aria-labelledby="schedTitle" data-sched data-sched-summary={m.summary} data-sched-mode={st.verdict || 'none'}>
      <div className="wrap sched__in">
        <header className="sched__head">
          <p className="sched__kicker">
            <span className="sched__no">{mode ? mode.badge : '제3막'}</span>
            {mode ? mode.schedKicker : '선고 이행 — 판결 다음은 이번 주예요'}
          </p>
          <h2 className="sched__h" id="schedTitle">
            <IconTv size={26} />
            내 OTT 7일 TV 편성표
          </h2>
          <p className="sched__lede">
            {mode ? mode.schedLede : `AI 1위 ${m.total}편을 월~일 저녁 편성으로 옮겼어요. 내 OTT에 있으면 방송, 없으면 결방이에요.`}
          </p>
        </header>
        <div className="sched__bar">
          <p className="sched__sum" data-sched-sum>
            현재 조합({m.comboLabel})으로 이번 주 {m.total}편 중 <b>{m.airing}편 방송</b> · <b>{m.off}편 결방</b>!
          </p>
          {m.fill ? (
            <button
              type="button"
              className="sched__fill"
              data-sched-fill={m.fill.key}
              data-sched-after={m.fill.after}
              data-sched-off-after={m.fill.offAfter}
              onClick={() => addOttKey(m.fill.key)}
            >
              <span className="sched__fillk">{m.fillLabel}</span>
              <span className="sched__filln">{m.fillNote}</span>
            </button>
          ) : null}
        </div>
        {mode && st.verdict === 'innocent' ? (
          <div className="binge" data-sched-binge>
            <p className="binge__top">
              <span className="binge__badge">본전 회수 모드</span>
              <b className="binge__t" data-binge-title>{mode.bingeTitle}</b>
              <span className="binge__prog" data-binge-prog>{`${doneN}/${airing.length}편`}</span>
            </p>
            <p className="binge__note" data-binge-note>{mode.bingeNote}</p>
            <ul className="binge__list" data-binge-list>
              {airing.map((it) => {
                const on = binge.indexOf(it.workId) >= 0;
                return (
                  <li key={it.workId}>
                    <button
                      type="button"
                      className={'binge__it' + (on ? ' is-on' : '')}
                      data-binge-item={it.workId}
                      aria-pressed={on}
                      onClick={() => toggleBinge(it.workId)}
                    >
                      <span className="binge__box" aria-hidden="true">{on ? <IconCheck size={12} /> : null}</span>
                      <span className="binge__meta">{`${it.day} ${it.time} · ${it.channel}`}</span>
                      <b className="binge__name">{it.title}</b>
                    </button>
                  </li>
                );
              })}
            </ul>
          </div>
        ) : (
          <div className="binge" data-sched-binge hidden>
            <p className="binge__top">
              <span className="binge__badge">본전 회수 모드</span>
              <b className="binge__t" data-binge-title />
            </p>
            <p className="binge__note" data-binge-note />
            <ul className="binge__list" data-binge-list />
          </div>
        )}
        <div className="sched__grid" data-sched-grid>
          {mainDays.map(({day, item}) => (
            <div key={day} className="sday" data-day={day}>
              <header className="sday__h">
                <b className="sday__d">{day}</b>
                <span className="sday__t">{item.time}</span>
              </header>
              <div className="sday__slots">
                <Prog it={item} wide={false} />
              </div>
            </div>
          ))}
        </div>
        {extras.length ? (
          <div className="sched__extra" data-sched-extra>
            <p className="sched__extrak">
              <IconClock size={14} />
              주말 2부 · 22:30 심야 특선
            </p>
            <div className="sched__extrarow">
              {extras.map((it) => (
                <Prog key={it.workId} it={it} wide />
              ))}
            </div>
          </div>
        ) : null}
        <p className="sched__rule" data-sched-rule>{channelRule(ds, m)}</p>
        <p className="sched__foot" data-sched-foot>
          편성은 내가 고른 OTT와 GenRank.com {ds.meta.week_label} AI 6곳 1위 {m.total}편만으로 짰어요. 없는 작품은 넣지 않았어요.
        </p>
      </div>
    </section>
  );
}
