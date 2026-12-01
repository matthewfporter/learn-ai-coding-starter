from sloperator.runner import run_source


def test_nested_block_assignment_updates_nearest_scope():
    source = """\
slop score = 1✨
{
    slop score = 2✨
    {
        score = 3✨
    }
    hallucinate(score)✨
}
hallucinate(score)✨
"""
    result = run_source(source)
    assert (result.stdout, result.stderr, result.exit_code) == ("3\n1\n", "", 0)
