"""Initial schema — all core tables

Revision ID: 001
Revises:
Create Date: 2026-07-20 00:00:00.000000

Creates all core application tables:
  - market_analyses
  - return_predictions
  - investors
  - outreach_materials
  - reports
  - data_sources
"""
from alembic import op
import sqlalchemy as sa
from sqlalchemy.dialects import postgresql

# revision identifiers, used by Alembic.
revision = '001'
down_revision = None
branch_labels = None
depends_on = None


def upgrade() -> None:
    # ── market_analyses ──────────────────────────────────────────────────────
    op.create_table(
        'market_analyses',
        sa.Column('id', sa.Integer(), nullable=False),
        sa.Column('league', sa.String(length=50), nullable=False),
        sa.Column('analysis_date', sa.DateTime(), nullable=False, server_default=sa.text('now()')),
        sa.Column('timeframe', sa.String(length=20), nullable=False),
        sa.Column('viewership_current', sa.Integer(), nullable=True),
        sa.Column('viewership_yoy_growth', sa.Float(), nullable=True),
        sa.Column('viewership_trend', sa.String(length=20), nullable=True),
        sa.Column('viewership_forecast', sa.Integer(), nullable=True),
        sa.Column('attendance_avg', sa.Integer(), nullable=True),
        sa.Column('attendance_yoy_growth', sa.Float(), nullable=True),
        sa.Column('attendance_capacity_utilization', sa.Float(), nullable=True),
        sa.Column('sponsorship_revenue', sa.Float(), nullable=True),
        sa.Column('sponsorship_yoy_growth', sa.Float(), nullable=True),
        sa.Column('media_rights_value', sa.Float(), nullable=True),
        sa.Column('media_rights_expiration', sa.String(length=10), nullable=True),
        sa.Column('media_rights_projected', sa.Float(), nullable=True),
        sa.Column('sentiment_score', sa.Float(), nullable=True),
        sa.Column('trending_topics', sa.JSON(), nullable=True),
        sa.Column('investment_score', sa.Float(), nullable=True),
        sa.Column('recommendation', sa.String(length=50), nullable=True),
        sa.Column('full_analysis', sa.JSON(), nullable=True),
        sa.Column('created_at', sa.DateTime(), nullable=True, server_default=sa.text('now()')),
        sa.Column('updated_at', sa.DateTime(), nullable=True, server_default=sa.text('now()')),
        sa.PrimaryKeyConstraint('id')
    )
    op.create_index('ix_market_analyses_id', 'market_analyses', ['id'], unique=False)
    op.create_index('ix_market_analyses_league', 'market_analyses', ['league'], unique=False)

    # ── return_predictions ───────────────────────────────────────────────────
    op.create_table(
        'return_predictions',
        sa.Column('id', sa.Integer(), nullable=False),
        sa.Column('market_analysis_id', sa.Integer(), sa.ForeignKey('market_analyses.id'), nullable=True),
        sa.Column('initial_investment', sa.Float(), nullable=False),
        sa.Column('ownership_stake', sa.Float(), nullable=False),
        sa.Column('investment_date', sa.String(length=20), nullable=False),
        sa.Column('revenue_forecast', sa.JSON(), nullable=True),
        sa.Column('valuation_forecast', sa.JSON(), nullable=True),
        sa.Column('roi_5_year', sa.Float(), nullable=True),
        sa.Column('irr', sa.Float(), nullable=True),
        sa.Column('moic', sa.Float(), nullable=True),
        sa.Column('best_case_irr', sa.Float(), nullable=True),
        sa.Column('best_case_roi', sa.Float(), nullable=True),
        sa.Column('base_case_irr', sa.Float(), nullable=True),
        sa.Column('base_case_roi', sa.Float(), nullable=True),
        sa.Column('worst_case_irr', sa.Float(), nullable=True),
        sa.Column('worst_case_roi', sa.Float(), nullable=True),
        sa.Column('risk_factors', sa.JSON(), nullable=True),
        sa.Column('full_prediction', sa.JSON(), nullable=True),
        sa.Column('created_at', sa.DateTime(), nullable=True, server_default=sa.text('now()')),
        sa.Column('updated_at', sa.DateTime(), nullable=True, server_default=sa.text('now()')),
        sa.PrimaryKeyConstraint('id')
    )
    op.create_index('ix_return_predictions_id', 'return_predictions', ['id'], unique=False)

    # ── investors ────────────────────────────────────────────────────────────
    op.create_table(
        'investors',
        sa.Column('id', sa.Integer(), nullable=False),
        sa.Column('external_id', sa.String(length=100), nullable=True),
        sa.Column('name', sa.String(length=200), nullable=False),
        sa.Column('investor_type', sa.String(length=50), nullable=False),
        sa.Column('overall_score', sa.Float(), nullable=True),
        sa.Column('sports_history_score', sa.Float(), nullable=True),
        sa.Column('womens_sports_score', sa.Float(), nullable=True),
        sa.Column('capacity_score', sa.Float(), nullable=True),
        sa.Column('geographic_score', sa.Float(), nullable=True),
        sa.Column('network_score', sa.Float(), nullable=True),
        sa.Column('aum', sa.Float(), nullable=True),
        sa.Column('typical_check_size', sa.Float(), nullable=True),
        sa.Column('investment_history', sa.JSON(), nullable=True),
        sa.Column('primary_contact_name', sa.String(length=200), nullable=True),
        sa.Column('primary_contact_title', sa.String(length=100), nullable=True),
        sa.Column('primary_contact_email', sa.String(length=200), nullable=True),
        sa.Column('primary_contact_linkedin', sa.String(length=300), nullable=True),
        sa.Column('company_website', sa.String(length=300), nullable=True),
        sa.Column('fit_analysis', sa.JSON(), nullable=True),
        sa.Column('recommended_approach', sa.Text(), nullable=True),
        sa.Column('data_source', sa.String(length=100), nullable=True),
        sa.Column('last_updated', sa.DateTime(), nullable=True, server_default=sa.text('now()')),
        sa.Column('created_at', sa.DateTime(), nullable=True, server_default=sa.text('now()')),
        sa.Column('is_active', sa.Boolean(), nullable=True, server_default='true'),
        sa.Column('contacted', sa.Boolean(), nullable=True, server_default='false'),
        sa.Column('contact_date', sa.DateTime(), nullable=True),
        sa.PrimaryKeyConstraint('id')
    )
    op.create_index('ix_investors_id', 'investors', ['id'], unique=False)
    op.create_index('ix_investors_name', 'investors', ['name'], unique=False)
    op.create_index('ix_investors_external_id', 'investors', ['external_id'], unique=True)
    op.create_index('ix_investors_overall_score', 'investors', ['overall_score'], unique=False)

    # ── outreach_materials ───────────────────────────────────────────────────
    op.create_table(
        'outreach_materials',
        sa.Column('id', sa.Integer(), nullable=False),
        sa.Column('investor_id', sa.Integer(), sa.ForeignKey('investors.id'), nullable=False),
        sa.Column('material_type', sa.String(length=50), nullable=False),
        sa.Column('subject_line', sa.String(length=300), nullable=True),
        sa.Column('content', sa.Text(), nullable=True),
        sa.Column('structured_content', sa.JSON(), nullable=True),
        sa.Column('status', sa.String(length=50), nullable=True, server_default='draft'),
        sa.Column('sent_date', sa.DateTime(), nullable=True),
        sa.Column('created_at', sa.DateTime(), nullable=True, server_default=sa.text('now()')),
        sa.Column('updated_at', sa.DateTime(), nullable=True, server_default=sa.text('now()')),
        sa.PrimaryKeyConstraint('id')
    )
    op.create_index('ix_outreach_materials_id', 'outreach_materials', ['id'], unique=False)

    # ── reports ──────────────────────────────────────────────────────────────
    op.create_table(
        'reports',
        sa.Column('id', sa.Integer(), nullable=False),
        sa.Column('report_type', sa.String(length=50), nullable=False),
        sa.Column('title', sa.String(length=300), nullable=False),
        sa.Column('market_analysis_id', sa.Integer(), sa.ForeignKey('market_analyses.id'), nullable=True),
        sa.Column('return_prediction_id', sa.Integer(), sa.ForeignKey('return_predictions.id'), nullable=True),
        sa.Column('executive_summary', sa.Text(), nullable=True),
        sa.Column('full_content', sa.JSON(), nullable=True),
        sa.Column('generated_by', sa.String(length=100), nullable=True),
        sa.Column('created_at', sa.DateTime(), nullable=True, server_default=sa.text('now()')),
        sa.PrimaryKeyConstraint('id')
    )
    op.create_index('ix_reports_id', 'reports', ['id'], unique=False)

    # ── data_sources ─────────────────────────────────────────────────────────
    op.create_table(
        'data_sources',
        sa.Column('id', sa.Integer(), nullable=False),
        sa.Column('source_name', sa.String(length=100), nullable=False),
        sa.Column('source_type', sa.String(length=50), nullable=False),
        sa.Column('is_active', sa.Boolean(), nullable=True, server_default='true'),
        sa.Column('last_successful_fetch', sa.DateTime(), nullable=True),
        sa.Column('last_error', sa.Text(), nullable=True),
        sa.Column('last_error_date', sa.DateTime(), nullable=True),
        sa.Column('fetch_frequency', sa.String(length=50), nullable=True),
        sa.Column('data_points_collected', sa.Integer(), nullable=True, server_default='0'),
        sa.Column('created_at', sa.DateTime(), nullable=True, server_default=sa.text('now()')),
        sa.Column('updated_at', sa.DateTime(), nullable=True, server_default=sa.text('now()')),
        sa.UniqueConstraint('source_name'),
        sa.PrimaryKeyConstraint('id')
    )
    op.create_index('ix_data_sources_id', 'data_sources', ['id'], unique=False)


def downgrade() -> None:
    op.drop_index('ix_data_sources_id', table_name='data_sources')
    op.drop_table('data_sources')

    op.drop_index('ix_reports_id', table_name='reports')
    op.drop_table('reports')

    op.drop_index('ix_outreach_materials_id', table_name='outreach_materials')
    op.drop_table('outreach_materials')

    op.drop_index('ix_investors_overall_score', table_name='investors')
    op.drop_index('ix_investors_external_id', table_name='investors')
    op.drop_index('ix_investors_name', table_name='investors')
    op.drop_index('ix_investors_id', table_name='investors')
    op.drop_table('investors')

    op.drop_index('ix_return_predictions_id', table_name='return_predictions')
    op.drop_table('return_predictions')

    op.drop_index('ix_market_analyses_league', table_name='market_analyses')
    op.drop_index('ix_market_analyses_id', table_name='market_analyses')
    op.drop_table('market_analyses')
