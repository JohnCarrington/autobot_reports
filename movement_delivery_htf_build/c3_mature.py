"""Exploratory combined evidence: C3-E early route only when the campaign
has a *subsequent* W3 supporting correction already known at the candidate
anchor (a mature dominant move, not just a newly initialized leg).
Strong C1 confirmation and restoration remain unchanged.
Predeclared after studying C3-S/E, before running this variant; retrospective.
"""
from c3 import EnvelopeEngine
class MatureEngine(EnvelopeEngine):
    POLICY='mature_envelope'
    def _envelope_guard(self,i,a):
        allow,ev=super()._envelope_guard(i,a)
        prior=self.campaign.origin.formation
        opposite='low' if a.swing.side=='high' else 'high'
        pivots=[x for x in self.ladders[opposite][3] if prior<x.formation<a.swing.formation and x.confirmed[3]<=a.swing.formation]
        q=pivots[-1] if pivots else None
        return allow and q is not None,{**ev,'guard':'recovered correction depth with mature W3 protection','supporting_W3':self._time(q.formation) if q else '', 'supporting_W3_known':self._time(q.confirmed[3]) if q else '', 'supporting_W3_price':str(q.value) if q else ''}
