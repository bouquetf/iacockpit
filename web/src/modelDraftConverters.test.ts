import { expect, test } from 'vitest';
import { type ModelDraft, ModelDraftFromJSON, ModelDraftToJSON } from './generated/models/ModelDraft';
import {
  type ModelDraftRequest,
  ModelDraftRequestFromJSON,
  ModelDraftRequestToJSON,
} from './generated/models/ModelDraftRequest';

const request: ModelDraftRequest = {
  name: 'Recruitment',
  types: [
    { name: 'Application', properties: [{ name: 'Title', kind: 'text', required: true }] },
    { name: 'Interview', properties: [{ name: 'Date', kind: 'date', required: false }] },
  ],
};

const applicationId = '00000000-0000-4000-8000-000000000003';
const interviewId = '00000000-0000-4000-8000-000000000004';
const draft: ModelDraft = {
  id: '00000000-0000-4000-8000-000000000001',
  projectId: '00000000-0000-4000-8000-000000000002',
  revision: 0,
  name: request.name,
  types: [
    {
      id: applicationId, name: 'Application',
      properties: [{ id: '00000000-0000-4000-8000-000000000005', name: 'Title', kind: 'text', required: true }],
    },
    {
      id: interviewId, name: 'Interview',
      properties: [{ id: '00000000-0000-4000-8000-000000000006', name: 'Date', kind: 'date', required: false }],
    },
  ],
};

const interviews = {
  name: 'Interviews', min: 0, max: 2,
  examples: [{ source: 'A', targets: ['First', 'Second'] }, { source: 'B', targets: [] }],
};
const applications = { name: 'Applications', min: 0 };
const requestWithRelations: ModelDraftRequest = {
  ...request,
  relations: [
    { ...interviews, source: 'Application', target: 'Interview' },
    { ...applications, source: 'Interview', target: 'Application' },
  ],
};
const draftWithRelations: ModelDraft = {
  ...draft,
  relations: [
    {
      ...interviews, id: '00000000-0000-4000-8000-000000000007',
      sourceTypeId: applicationId, targetTypeId: interviewId,
    },
    {
      ...applications, id: '00000000-0000-4000-8000-000000000008',
      sourceTypeId: interviewId, targetTypeId: applicationId,
    },
  ],
};

function wireJson(value: unknown): unknown {
  return JSON.parse(JSON.stringify(value));
}

test.each([
  { format: '039', input: request, output: draft },
  { format: '040', input: requestWithRelations, output: draftWithRelations },
])('preserves the $format request and response in both conversion directions', ({ input, output }) => {
  expect(ModelDraftRequestFromJSON(wireJson(input))).toEqual(input);
  expect(ModelDraftFromJSON(wireJson(output))).toEqual(output);
  expect(wireJson(ModelDraftRequestToJSON(wireJson(input)))).toStrictEqual(input);
  expect(wireJson(ModelDraftToJSON(wireJson(output)))).toStrictEqual(output);
});
