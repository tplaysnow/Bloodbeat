"""Run with python -m unittest discover -s tests -v. No compiler or GPU needed."""
from contextlib import redirect_stdout
from io import StringIO
from types import SimpleNamespace
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest import TestCase, mock
import sys

sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'tools'))
import project as pj
import production
import bloodbeat as bb


class StudioTests(TestCase):
    def setUp(self):
        temp=TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.root=Path(temp.name)
        for obj,key,where in ((pj,'PROJECTS','projects'),(bb,'PROJECTS','projects'),(bb,'OUT','out')):
            patch=mock.patch.object(obj,key,self.root/where)
            patch.start()
            self.addCleanup(patch.stop)
        self.folder=pj.create('bells','ad','Bells',96,'A knock becomes a kick.')
        self.p=pj.read(self.folder/'project.json')

    def test_preserved_archive(self):
        known=pj.read(pj.ROOT/'reference'/'fingerprints.json')
        self.assertEqual(known['files'],production.treehash(pj.REFERENCE))

    def test_clock_matches_after_hours(self):
        self.p['bars']=32
        spec=pj.plan(self.p,self.folder)
        self.assertEqual((4800,3840000,80),(spec['frames'],spec['samples'],spec['seconds']))

    def test_fractional_grid_never_drifts(self):
        for bpm in [71,97,137,193]:
            self.p.update(bpm=bpm,bars=73)
            data=pj.plan(self.p,self.folder)
            self.assertEqual(data['samples'],data['frames']*800)
            self.assertLessEqual(abs(data['seconds']-73*240/bpm),1/120)
            self.assertEqual(data['scenes'][-1]['until'],data['frames'])

    def test_templates_and_orientations(self):
        for mode in pj.MODES:
            folder=pj.create('test-'+mode,mode,'Anthem',112)
            cfg=pj.read(folder/'project.json')
            for layout in pj.SIZES:
                stage=self.root/'stage'
                pj.generate(cfg,folder,stage,layout)
                source=(stage/'film'/'timeline.blood').read_text()
                self.assertIn('TALL: bool = '+str(layout=='vertical').lower(),source)
                self.assertIn('const LENGTH: u64 = '+str(pj.plan(cfg,folder)['samples']),source)

    def test_conflicts_and_brief(self):
        self.assertIn('A knock becomes a kick.',(self.folder/'BRIEF.md').read_text())
        with self.assertRaises(ValueError):
            pj.create('bells','song','Again',100)
        self.assertEqual(self.p,pj.read(self.folder/'project.json'))

    def test_bad_names_and_escaping_asset(self):
        for name in ['../asset','NUL','com1','under_score','a/b','a.b']:
            with self.assertRaises(ValueError):
                pj.slug(name)
        with self.assertRaises(ValueError):
            pj.asset(self.folder,'../score.blood')

    def test_no_unsourced_stat(self):
        scene=self.p['scenes'][0]
        scene.update(kind='stat',title='10x')
        with self.assertRaisesRegex(ValueError,'source'):
            pj.validate(self.p,self.folder)
        scene.update(source='Synthetic validation fixture')
        pj.validate(self.p,self.folder)

    def test_display_text_and_zero_length_shot(self):
        self.p['scenes'][1]['beat']=0.0001
        with self.assertRaises(ValueError):
            pj.validate(self.p,self.folder)
        self.p['scenes'][1].update(beat=8,title='$x')
        with self.assertRaises(ValueError):
            pj.validate(self.p,self.folder)

    def test_external_audio_requires_credit(self):
        self.p['audio']='input.wav'
        (self.folder/'assets'/'input.wav').touch()
        with self.assertRaisesRegex(ValueError,'audioCredit'):
            pj.validate(self.p,self.folder)
        self.p['audioCredit']='Test fixture'
        pj.validate(self.p,self.folder)

    def test_bad_cues(self):
        for cue in [dict(kind='click',beat=32),dict(kind='sweep',beat=0.1),
                    dict(kind='unknown',beat=2),dict(kind='hit',beat=2,gain=-1)]:
            with self.assertRaises(ValueError):
                pj.validate(dict(self.p,fx=[cue]),self.folder)

    def test_placeholder_ad_cannot_ship(self):
        with redirect_stdout(StringIO()),self.assertRaisesRegex(ValueError,'placeholder'):
            bb.take(SimpleNamespace(command='render',name='bells'))

    def test_recommendation_tracks_real_work(self):
        def guide():
            output=StringIO()
            with redirect_stdout(output):
                bb.next_step('bells')
            return output.getvalue()
        self.assertIn('run audio',guide())
        report=dict(inputs=production.treehash(self.folder),engine=production.treehash(pj.STUDIO),
                    tools=production.treehash(pj.ROOT/'tools'),command='audio')
        pj.write(bb.OUT/'bells'/'test-audio'/'report.json',report)
        self.assertIn('run preview',guide())
        pj.write(self.folder/'BRIEF.md','Editorial notes')
        self.assertIn('run preview',guide())
        pj.write(self.folder/'score.blood','Revised arrangement')
        self.assertIn('run audio',guide())
