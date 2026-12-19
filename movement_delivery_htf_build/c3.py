"""C1 plus C2 early evidence and higher-level trend protection.
Two predeclared protection policies: hierarchical prior swing (C3-S), or
previously tested recovered-correction depth (C3-E). C1 F2 stays available
regardless of warnings, preserving the original strong confirmation route.
No trading logic; this module accepts only completed H4 observations.
"""
import c1
from c1 import Bar, Anchor, Break, above_on_side, beyond_opposite, D

class Engine(c1.Engine):
    POLICY='structure'
    def __init__(self):
        super().__init__()
        self.weak={}
        self.warnings=[]
        self.guard_decisions=[]
        self._route=''
        self._evidence={}

    def _invalidate(self,i):
        super()._invalidate(i)
        # C1's lifetime rule also discards all associated weak candidates.
        for side,k in list(self.weak):
            if k not in self.active[side]:del self.weak[side,k]

    def _patterns(self,new,i):
        self._pairs(new,i)
        incoming=[]
        for side in c1.SIDES:
            for a in self.active[side].values():
                if a.f1 is None:
                    self._observe_break(a,i,1)
                elif a.f2 is None:
                    # Independent W1 evidence: the first C2-eligible pair is
                    # kept WITHOUT clearing or consuming the native C1 pairs.
                    key=(side,a.swing.formation)
                    if key not in self.weak:
                        pairs=[(b,c) for b,c in a.second_pairs if b.rank>=1 and beyond_opposite(side,self.bars[i].close,b.value)]
                        if pairs:
                            b,c=min(pairs,key=lambda z:(z[1].formation,z[0].formation))
                            self.weak[key]=Break(i,self.bars[i].close,b,c)
                            row={'kind':'C2_warning','time':self._time(i),'side':side,'anchor_time':self._time(a.swing.formation),'break_level':str(b.value),'close':str(self.bars[i].close),'A':self._swing_evidence(a.swing),'D':self._swing_evidence(b),'E':self._swing_evidence(c)}
                            self.warnings.append(row);self.ledger.append(row)
                    if self._observe_break(a,i,2) is not None:incoming.append(a)
        return incoming

    def _structural_guard(self,i,a):
        # The last confirmed W3 corrective swing in this established campaign
        # BEFORE the running extreme A, otherwise the last confirmed W2.
        # A promotion must already be known by A's formation close: subsequent
        # correction information cannot retrospectively move the protected level.
        prior=self.campaign.origin.formation
        opposite='low' if a.swing.side=='high' else 'high'
        for rank in (3,2):
            eligible=[s for s in self.ladders[opposite][rank] if prior<s.formation<a.swing.formation and s.confirmed[rank]<=a.swing.formation]
            if eligible:
                q=eligible[-1]
                return beyond_opposite(a.swing.side,self.bars[i].close,q.value),{'guard':'prior protected swing','rank':rank,'protected_time':self._time(q.formation),'protected_price':str(q.value),'known_at':self._time(q.confirmed[rank])}
        return False,{'guard':'prior protected swing','rank':None,'reason':'no previously confirmed intermediate/long-term correction within campaign'}

    def _envelope_guard(self,i,a):
        # Previously documented recovered-pullback envelope: only corrections
        # which recovered to a NEW raw trend extreme prior to A count.
        # The depth is objectively measured from the old high/low to worst
        # completed opposing close, not a fitted pip/time threshold.
        s=a.swing.side; sign=D(1) if s=='high' else D(-1)
        old=self.campaign.origin.formation+1; depth=D(0); largest=D(0); recovered=0
        for j in range(old,a.swing.formation+1):
            bar=self.bars[j]
            if above_on_side(s,getattr(bar,s),getattr(self.bars[old],s)):
                if depth>0: recovered+=1
                largest=max(largest,depth);old=j;depth=D(0)
            depth=max(depth,sign*(getattr(self.bars[old],s)-bar.close),D(0))
        adverse=sign*(a.swing.value-self.bars[i].close)
        return largest>0 and adverse>largest,{'guard':'recovered correction depth','completed_depth_pips':str(largest),'current_adverse_pips':str(adverse),'positive_recovered_count':recovered}

    def _launch_weak(self,i,a,weak,previous,route,evidence):
        # Construct a temporary state-input Anchor. Do not mutate C1's ongoing
        # candidate or consume its strong F2 (separate observation histories).
        # Actual confirmation time is today, not the earlier warning time.
        aa=Anchor(a.swing,f1=a.f1,f2=Break(i,self.bars[i].close,weak.reaction,weak.retest))
        self._route=route;self._evidence={'warning_time':self._time(weak.time),**evidence}
        self._establish(i,aa,previous)
        self._route='';self._evidence={}

    def _establish(self,i,a,previous):
        super()._establish(i,a,previous)
        self.states[-1].update(confirmation_route=self._route or 'C1_strong',**self._evidence)
        self.ledger[-1].update(confirmation_route=self._route or 'C1_strong',**self._evidence)

    def _state(self,i,incoming):
        if self.campaign is None:
            # Same EARLY startup semantics as C2: there is no established
            # campaign to protect yet. On simultaneous candidates use original
            # chronological anchor identity tie-break, strong preferred for same A.
            candidates=[]
            for a in incoming:candidates.append((a.swing.formation,a.swing.side,0,a,None))
            for (s,k),w in self.weak.items():
                if w.time==i and k in self.active[s]:candidates.append((k,s,1,self.active[s][k],w))
            if candidates:
                _,_,_,a,w=min(candidates,key=lambda x:x[:3])
                if w is None:self._establish(i,a,None)
                else:self._launch_weak(i,a,w,None,'C2_initial',{'guard':'no established trend yet'})
            return
        before=len(self.states)
        # C1 updates running extreme, prioritizes restoration and accepts any
        # strong F2, unchanged. If it actually changes state, stop for this bar.
        super()._state(i,incoming)
        if len(self.states)>before:
            if self.states[-1]['reason'].startswith('origin invalidation'):
                self.states[-1]['confirmation_route']='C1_restoration';self.ledger[-1]['confirmation_route']='C1_restoration'
            return
        c=self.campaign;key=(c.side,self.running); weak=self.weak.get(key);a=self.active[c.side].get(self.running)
        if a is None or weak is None:return
        if not beyond_opposite(c.side,self.bars[i].close,weak.reaction.value):return # warning must still be valid on current close
        guard,ev=(self._structural_guard if self.POLICY=='structure' else self._envelope_guard)(i,a)
        info={'kind':'guard_decision','time':self._time(i),'campaign_direction':c.direction,'anchor_time':self._time(a.swing.formation),'warning_time':self._time(weak.time),'close':str(self.bars[i].close),'allowed':guard,**ev}
        self.guard_decisions.append(info);self.ledger.append(info)
        if guard:self._launch_weak(i,a,weak,c.direction,'protected_C2',ev)

    def checkpoint(self):
        return {'engine_version':'C3-1.0-research','policy':self.POLICY,'bars':[b.as_dict() for b in self.bars]}
    @classmethod
    def from_checkpoint(cls,c):
        if c.get('engine_version')!='C3-1.0-research' or c.get('policy')!=cls.POLICY:raise ValueError('Checkpoint version/policy mismatch')
        e=cls()
        for row in c['bars']:e.update(Bar(**row))
        return e

class EnvelopeEngine(Engine):
    POLICY='envelope'
