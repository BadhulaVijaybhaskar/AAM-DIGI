#!/bin/bash
# AAM Agent Simulation Script
# Creates test proposals from all agents for validation

echo "🚀 Starting AAM Agent Simulation..."

# Agent endpoints
AGENTS=(
    "atom_content:8010"
    "atom_creative:8011" 
    "atom_social:8012"
    "atom_mail:8013"
    "atom_ads:8014"
    "atom_analytics:8015"
)

CAMPAIGN_ID="550e8400-e29b-41d4-a716-446655440000"

# Create proposals for each agent
for agent_port in "${AGENTS[@]}"; do
    IFS=':' read -r agent port <<< "$agent_port"
    echo "📝 Creating proposals for $agent on port $port..."
    
    for i in {1..5}; do
        case $agent in
            "atom_content")
                curl -X POST "http://localhost:$port/agent/propose" \
                     -H "Content-Type: application/json" \
                     -d "{
                         \"campaign_id\": \"$CAMPAIGN_ID\",
                         \"type\": \"blog_post\",
                         \"topic\": \"AI Marketing Automation $i\",
                         \"length\": \"medium\",
                         \"target_audience\": \"developers\",
                         \"seo_keywords\": [\"AI\", \"marketing\", \"automation\"]
                     }" \
                     --silent --output /dev/null
                ;;
            "atom_ads")
                curl -X POST "http://localhost:$port/agent/propose" \
                     -H "Content-Type: application/json" \
                     -d "{
                         \"campaign_id\": \"$CAMPAIGN_ID\",
                         \"platform\": \"google_ads\",
                         \"campaign_type\": \"search\",
                         \"budget\": $((500 + i * 100)),
                         \"target_audience\": \"developers\",
                         \"keywords\": [\"cloud computing\", \"serverless\", \"atom cloud\"]
                     }" \
                     --silent --output /dev/null
                ;;
            "atom_social")
                curl -X POST "http://localhost:$port/agent/propose" \
                     -H "Content-Type: application/json" \
                     -d "{
                         \"campaign_id\": \"$CAMPAIGN_ID\",
                         \"platform\": \"linkedin\",
                         \"content_type\": \"post\",
                         \"topic\": \"Cloud Development Trends $i\",
                         \"tone\": \"professional\",
                         \"include_hashtags\": true
                     }" \
                     --silent --output /dev/null
                ;;
            *)
                # Generic proposal for other agents
                curl -X POST "http://localhost:$port/agent/propose" \
                     -H "Content-Type: application/json" \
                     -d "{
                         \"campaign_id\": \"$CAMPAIGN_ID\",
                         \"type\": \"test_proposal_$i\"
                     }" \
                     --silent --output /dev/null
                ;;
        esac
        
        if [ $? -eq 0 ]; then
            echo "  ✅ Proposal $i created for $agent"
        else
            echo "  ❌ Failed to create proposal $i for $agent"
        fi
    done
done

echo ""
echo "📊 Checking CRM for created proposals..."
curl -s "http://localhost:8002/crm/proposals" | jq '.[] | {id, agent, type, status}' || echo "CRM not responding or jq not installed"

echo ""
echo "✅ Simulation completed!"
echo "💡 Check http://localhost:8002/crm/proposals to see all created proposals"