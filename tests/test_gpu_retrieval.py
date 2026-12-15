import os
import pytest

pytestmark=[pytest.mark.gpu,pytest.mark.skipif(os.getenv('CRITICRAG_TEST_GPU')!='1',reason='Set CRITICRAG_TEST_GPU=1 for real CUDA tests')]


def test_cuda_bm25_rrf_reference():
    from retrieval.bm25 import BM25
    from retrieval.rrf import fuse
    docs=[{'chunk_id':'z','text':'alpha beta beta'},{'chunk_id':'a','text':'alpha gamma'},{'chunk_id':'b','text':'nothing'}]
    cpu,gpu=BM25(docs,device='cpu'),BM25(docs,device='cuda:0')
    for query in ['alpha beta','missing','gamma']:
        expected,actual=cpu.search(query,3),gpu.search(query,3)
        assert [r['chunk_id'] for r in expected]==[r['chunk_id'] for r in actual]
        assert [r['score'] for r in actual]==pytest.approx([r['score'] for r in expected],abs=1e-10)
    rankings=[cpu.search('alpha',3),cpu.search('beta',3)]
    actual,expected=fuse(rankings),fuse(rankings,device='cpu')
    assert [r['chunk_id'] for r in actual]==[r['chunk_id'] for r in expected]
    assert [r['score'] for r in actual]==pytest.approx([r['score'] for r in expected],abs=1e-12)


def test_dense_cuda_similarity_chunking():
    import torch
    from gpu.policy import stable_topk
    vectors=torch.tensor([[1.,0.],[0.,1.],[1.,0.]],device='cuda:0')
    scores=vectors@torch.tensor([1.,0.],device='cuda:0')
    assert stable_topk(scores,['z','b','a'],3)==[2,0,1]
